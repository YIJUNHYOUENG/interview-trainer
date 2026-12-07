"""main.py 의 답변 중복 처리(turn)·세션 잠금·리포트 재사용, claude_ai 의 재시도 시간 계산 시험. 가짜 모드, claude 호출 없음."""
import os
import sys
import unittest
from unittest import mock

os.environ["TRAINER_FAKE"] = "1"
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import main  # noqa: E402
import claude_ai  # noqa: E402
from fastapi import HTTPException  # noqa: E402
from rules import AiError, Result  # noqa: E402


def new_session(count=2, followups=1):
    with mock.patch.object(main, "save_log"):
        r = main.interview_start(main.StartRequest(questionCount=count, maxFollowups=followups))
    return r.sessionId


class TurnTest(unittest.TestCase):
    def setUp(self):
        p = mock.patch.object(main, "save_log")
        p.start()
        self.addCleanup(p.stop)
        self.sid = new_session()

    def ans(self, text="답", turn=None):
        return main.process_answer(self.sid, text, None, turn=turn)

    def test_sequential_turns(self):
        self.ans(turn=0)
        self.ans(turn=1)
        self.assertEqual(main.SESSIONS[self.sid].answered, 2)

    def test_duplicate_returns_cached_without_reprocessing(self):
        r1 = self.ans(turn=0)
        s = main.SESSIONS[self.sid]
        n_turns, followups, idx = len(s.turns), s.followups, s.topic_idx
        r2 = self.ans(turn=0)  # 앱이 시간 초과로 같은 답변 재전송
        self.assertIs(r1, r2)
        self.assertEqual((len(s.turns), s.followups, s.topic_idx, s.answered), (n_turns, followups, idx, 1))

    def test_wrong_turn_409(self):
        with self.assertRaises(HTTPException) as c:
            self.ans(turn=5)
        self.assertEqual(c.exception.status_code, 409)

    def test_turn_none_skips_check(self):
        self.ans(turn=None)
        self.ans(turn=None)
        self.assertEqual(main.SESSIONS[self.sid].answered, 2)

    def test_empty_answer_422_and_counter_unchanged(self):
        with self.assertRaises(HTTPException) as c:
            self.ans("  ", turn=0)
        self.assertEqual(c.exception.status_code, 422)
        self.assertEqual(main.SESSIONS[self.sid].answered, 0)
        self.ans("답", turn=0)  # 같은 turn 으로 다시 보낼 수 있다

    def test_unknown_session_404(self):
        with self.assertRaises(HTTPException) as c:
            main.process_answer("nope", "x", None)
        self.assertEqual(c.exception.status_code, 404)

    def test_busy_session_409(self):
        s = main.SESSIONS[self.sid]
        s.lock.acquire()
        try:
            with self.assertRaises(HTTPException) as c:
                self.ans(turn=0)
            self.assertEqual(c.exception.status_code, 409)
        finally:
            s.lock.release()

    def test_lock_released_after_error(self):
        with self.assertRaises(HTTPException):
            self.ans("", turn=0)
        self.assertFalse(main.SESSIONS[self.sid].lock.locked())

    def test_pending_metrics_attached_only_on_success(self):
        s = main.SESSIONS[self.sid]
        s.pending_metrics = {"wpm": 100}
        with self.assertRaises(HTTPException):
            main.process_answer(self.sid, "", None, use_pending=True)
        self.assertEqual(s.pending_metrics, {"wpm": 100})  # 실패하면 남아 있다
        main.process_answer(self.sid, "답", None, use_pending=True)
        self.assertIsNone(s.pending_metrics)
        self.assertEqual(s.turns[0].metrics, {"wpm": 100})

    def test_full_interview_ends_and_rejects_more(self):
        t = 0
        r = None
        for _ in range(20):
            r = self.ans(turn=t)
            t += 1
            if r.type == "end":
                break
        self.assertEqual(r.type, "end")
        with self.assertRaises(HTTPException) as c:
            self.ans(turn=t)
        self.assertEqual(c.exception.status_code, 409)


class FinishTest(unittest.TestCase):
    def setUp(self):
        p = mock.patch.object(main, "save_log")
        p.start()
        self.addCleanup(p.stop)

    def test_no_answers_409(self):
        sid = new_session()
        with self.assertRaises(HTTPException) as c:
            main.interview_finish(main.FinishRequest(sessionId=sid))
        self.assertEqual(c.exception.status_code, 409)

    def test_report_cached(self):
        sid = new_session()
        main.process_answer(sid, "답", None, turn=0)
        with mock.patch.object(main.ENGINE, "report", wraps=main.ENGINE.report) as rep:
            a = main.interview_finish(main.FinishRequest(sessionId=sid))
            b = main.interview_finish(main.FinishRequest(sessionId=sid))
        self.assertIs(a, b)
        self.assertEqual(rep.call_count, 1)

    def test_unknown_session(self):
        with self.assertRaises(HTTPException) as c:
            main.interview_finish(main.FinishRequest(sessionId="nope"))
        self.assertEqual(c.exception.status_code, 404)


class ClaudeRetryTest(unittest.TestCase):
    """ClaudeEngine.answer 의 재시도: 남은 시간이 충분할 때만, 실패하면 첫 응답 사용."""

    DATA_FOLLOWUP = {"type": "followup", "topic": "T", "question": "q?", "score": 3, "comment": "c"}

    def run_answer(self, side_effect, clock, left=0, last=True):
        eng = claude_ai.ClaudeEngine()
        s = mock.Mock()
        s.req = main.StartRequest()
        s.turns = [main.Turn("T", "Q")]
        s.claude_session_id = None
        with mock.patch.object(claude_ai, "call_claude", side_effect=side_effect) as cc, \
             mock.patch.object(claude_ai.time, "monotonic", side_effect=clock), \
             mock.patch.object(claude_ai, "system_prompt", return_value="sys"):
            res = eng.answer(s, "a", left, last)
        return res, cc

    def test_rule_violation_retries_with_remaining_timeout(self):
        fixed = dict(self.DATA_FOLLOWUP, type="end", question="")
        res, cc = self.run_answer([(self.DATA_FOLLOWUP, "s1"), (fixed, "s2")], [0.0, 30.0])
        self.assertEqual(cc.call_count, 2)
        self.assertAlmostEqual(cc.call_args_list[1].kwargs["timeout"], claude_ai.TIMEOUT - 30.0)
        self.assertEqual(res.type, "end")

    def test_no_retry_when_time_short(self):
        res, cc = self.run_answer([(self.DATA_FOLLOWUP, "s1")], [0.0, claude_ai.TIMEOUT - 5])
        self.assertEqual(cc.call_count, 1)
        self.assertEqual(res.type, "followup")  # 바로잡기는 main 이 한다

    def test_retry_failure_falls_back_to_first(self):
        res, cc = self.run_answer([(self.DATA_FOLLOWUP, "s1"), AiError(504, "시간 초과")], [0.0, 10.0])
        self.assertEqual(cc.call_count, 2)
        self.assertEqual(res.type, "followup")

    def test_no_retry_when_rule_ok(self):
        res, cc = self.run_answer([(self.DATA_FOLLOWUP, "s1")], [0.0, 1.0], left=1, last=False)
        self.assertEqual(cc.call_count, 1)


class ViolationFallbackTest(unittest.TestCase):
    def test_discard_question_when_ai_type_corrected(self):
        """AI 가 followup 을 고집했지만 서버 규칙은 next: followup 질문을 쓰지 않는다."""
        with mock.patch.object(main, "save_log"):
            sid = new_session(count=2, followups=0)
            bad = Result(type="followup", topic="T", question="꼬리질문입니다", score=3, comment="c")
            with mock.patch.object(main.ENGINE, "answer", return_value=bad):
                r = main.process_answer(sid, "답", None, turn=0)
        self.assertEqual(r.type, "next")
        self.assertNotEqual(r.question, "꼬리질문입니다")
        self.assertTrue(r.question)


if __name__ == "__main__":
    unittest.main()
