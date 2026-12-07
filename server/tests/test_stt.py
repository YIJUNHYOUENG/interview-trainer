"""stt.py 의 순수 로직(샘플 변환·음량·전처리·힌트·환각 필터) 시험. whisper 모델은 쓰지 않는다."""
import array
import math
import os
import sys
import unittest
from types import SimpleNamespace

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import stt  # noqa: E402


def sine(n, amp, rate=16000, hz=440):
    return array.array("h", [int(amp * math.sin(2 * math.pi * hz * i / rate)) for i in range(n)])


class AsSamplesTest(unittest.TestCase):
    def test_array_passthrough(self):
        a = sine(100, 1000)
        self.assertIs(stt._as_samples(a), a)

    def test_bytes_converted_to_full_length(self):
        a = sine(100, 1000)
        b = stt._as_samples(a.tobytes())
        self.assertEqual(len(b), 100)  # 예전 버그: 앞 절반(50)만 보였다
        self.assertEqual(list(b), list(a))

    def test_odd_byte_trimmed(self):
        self.assertEqual(len(stt._as_samples(b"\x01\x00\x02")), 1)


class LevelTest(unittest.TestCase):
    def test_level_uses_whole_recording(self):
        a = array.array("h", [0] * 1000) + sine(1000, 16384)  # 앞 절반 무음
        peak, _ = stt.level(a)
        self.assertAlmostEqual(peak, 0.5, delta=0.01)

    def test_level_empty(self):
        self.assertEqual(stt.level(array.array("h")), (0.0, -120.0))

    def test_loudest_chunk_finds_late_speech(self):
        a = array.array("h", [0] * 16000) + sine(8000, 10000)
        self.assertGreater(stt.loudest_chunk_db(a, 16000), -20)

    def test_loudest_chunk_silence(self):
        self.assertLess(stt.loudest_chunk_db(array.array("h", [0] * 16000), 16000), -45)


class PrepareAudioTest(unittest.TestCase):
    def test_quiet_audio_amplified_to_target(self):
        out = stt.prepare_audio(sine(16000, 3000), 16000)
        self.assertAlmostEqual(float(abs(out).max()), stt.TARGET_PEAK, delta=0.05)

    def test_gain_capped(self):
        out = stt.prepare_audio(sine(16000, 100), 16000)
        self.assertLessEqual(float(abs(out).max()), 0.0031 * stt.MAX_GAIN + 0.01)

    def test_loud_audio_not_amplified(self):
        out = stt.prepare_audio(sine(16000, 30000), 16000)
        self.assertGreater(float(abs(out).max()), 0.85)
        self.assertLessEqual(float(abs(out).max()), 1.0)

    def test_dc_removed(self):
        a = array.array("h", [5000 + v for v in sine(16000, 1000)])
        out = stt.prepare_audio(a, 16000)
        self.assertAlmostEqual(float(out.mean()), 0.0, delta=0.01)

    def test_resample_length(self):
        self.assertEqual(len(stt.prepare_audio(sine(8000, 1000, rate=8000), 8000)), 16000)

    def test_empty(self):
        self.assertEqual(len(stt.prepare_audio(array.array("h"), 16000)), 0)

    def test_silence_stays_silent(self):
        out = stt.prepare_audio(array.array("h", [0] * 1600), 16000)
        self.assertEqual(float(abs(out).max()), 0.0)


class PromptTest(unittest.TestCase):
    def test_with_question(self):
        p = stt.build_prompt("TCP 와   UDP 의 차이는?")
        self.assertIn("질문: TCP 와 UDP 의 차이는?", p)
        self.assertIn("REST API", p)

    def test_without_question(self):
        self.assertTrue(stt.build_prompt().startswith("개발자 기술 면접 답변입니다. 용어"))

    def test_long_question_truncated(self):
        p = stt.build_prompt("가" * 1000)
        self.assertLess(p.count("가"), 210)


def seg(text, logprob, no_speech=0.0):
    return SimpleNamespace(text=text, avg_logprob=logprob, no_speech_prob=no_speech)


class NoiseSegmentTest(unittest.TestCase):
    def test_hallucination_low_confidence_dropped(self):
        self.assertTrue(stt._is_noise_segment(seg(" 감사합니다. ", -0.9)))
        self.assertTrue(stt._is_noise_segment(seg("시청해 주셔서 감사합니다", -0.8)))

    def test_hallucination_phrase_but_confident_kept(self):
        self.assertFalse(stt._is_noise_segment(seg("감사합니다", -0.2)))

    def test_real_sentence_kept(self):
        self.assertFalse(stt._is_noise_segment(seg("TCP 는 연결 지향 프로토콜입니다", -0.3, 0.1)))

    def test_no_speech_dropped(self):
        self.assertTrue(stt._is_noise_segment(seg("음 그래서", -1.5, 0.8)))

    def test_no_speech_but_confident_kept(self):
        self.assertFalse(stt._is_noise_segment(seg("스레드는", -0.4, 0.8)))


if __name__ == "__main__":
    unittest.main()
