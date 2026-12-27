import os
import sqlite3
import tempfile
import unittest

import ai_service
import charts
import config
import database
import questions
import scoring


class TestLuminaCore(unittest.TestCase):
    def test_question_bank_integrity(self):
        for test_type, items in questions.QUESTION_BANK.items():
            self.assertEqual(len(items), 25, f"{test_type} must have 25 questions")
            for idx, q in enumerate(items, 1):
                self.assertIn("text", q)
                self.assertIn("options", q)
                self.assertGreaterEqual(len(q["options"]), 2)
                for label, tag in q["options"]:
                    self.assertTrue(label.strip())
                    self.assertTrue(tag.isascii(), f"Non-ASCII tag: {tag}")
                    self.assertLessEqual(
                        len(tag.encode("utf-8")),
                        64,
                        f"Tag exceeds Telegram callback_data limit: {tag}",
                    )
                    self.assertIn(
                        tag,
                        scoring.TAG_WEIGHTS[test_type],
                        f"Missing weight mapping for {test_type} Q{idx}: {tag}",
                    )

    def test_deterministic_scoring_and_range(self):
        for test_type, items in questions.QUESTION_BANK.items():
            first_tags = [q["options"][0][1] for q in items]
            last_tags = [q["options"][-1][1] for q in items]

            s1 = scoring.calculate_scores(first_tags, test_type)
            s1_repeat = scoring.calculate_scores(first_tags, test_type)
            s2 = scoring.calculate_scores(last_tags, test_type)

            self.assertEqual(s1, s1_repeat, "Scores must be deterministic")
            self.assertNotEqual(s1, s2, "Different answers should produce different profiles")
            for val in list(s1.values()) + list(s2.values()):
                self.assertGreaterEqual(val, 2.0)
                self.assertLessEqual(val, 10.0)

    def test_local_fallback_analysis_without_llm(self):
        self.assertFalse(config.is_llm_configured())
        tags_a = [q["options"][0][1] for q in questions.QUESTION_BANK["tech"]]
        tags_b = [q["options"][-1][1] for q in questions.QUESTION_BANK["tech"]]
        scores_a = scoring.calculate_scores(tags_a, "tech")
        scores_b = scoring.calculate_scores(tags_b, "tech")

        profile_text = ai_service.analyze_profile(tags_a, scores_a, "tech")
        self.assertIn("۱.", profile_text)
        self.assertIn("باگ سیستم", profile_text)

        same_match = ai_service.compute_compatibility_percent(scores_a, scores_a)
        diff_match = ai_service.compute_compatibility_percent(scores_a, scores_b)
        self.assertEqual(same_match, 99)
        self.assertLess(diff_match, same_match)

        match_text = ai_service.analyze_match(tags_a, scores_a, tags_b, scores_b, "tech")
        self.assertIn("درصد تطابق:", match_text)

        query = ai_service.plan_search_query("tech", tags_a, scores_a, "career")
        self.assertTrue(len(query) > 5)

        discovery = ai_service.synthesize_web_discovery(tags_a, scores_a, "1. Sample Title: snippet", "career")
        self.assertIn("Sample Title", discovery)

    def test_database_persistence_and_legacy_migration(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "legacy.db")
            with sqlite3.connect(db_path) as conn:
                conn.execute(
                    """
                    CREATE TABLE test_results (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        user_id INTEGER,
                        name TEXT,
                        test_type TEXT,
                        tags TEXT,
                        date_taken TEXT
                    )
                    """
                )
                conn.execute(
                    """
                    INSERT INTO test_results (user_id, name, test_type, tags, date_taken)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (111, "LegacyUser", "tech", "Hyper-focus, Analytical", "2026-10-01 12:00:00"),
                )
                conn.commit()

            database.init_db(db_path)
            sample_tags = [q["options"][0][1] for q in questions.QUESTION_BANK["tech"]]
            sample_scores = scoring.calculate_scores(sample_tags, "tech")
            database.save_test_result(222, "NewUser (@new)", "tech", sample_tags, sample_scores, db_path)

            legacy = database.get_user_test_profile(111, "tech", db_path)
            self.assertIsNotNone(legacy)
            self.assertEqual(legacy[0], ["Hyper-focus", "Analytical"])
            self.assertIsNone(legacy[1])

            latest = database.get_latest_user_profile(222, db_path)
            self.assertIsNotNone(latest)
            self.assertEqual(latest[0], "tech")
            self.assertEqual(latest[2], sample_scores)

            history = database.get_user_history(222, limit=5, db_path=db_path)
            self.assertEqual(len(history), 1)

    def test_radar_and_comparison_chart_generation(self):
        tags_a = [q["options"][0][1] for q in questions.QUESTION_BANK["tech"]]
        tags_b = [q["options"][-1][1] for q in questions.QUESTION_BANK["tech"]]
        scores_a = scoring.calculate_scores(tags_a, "tech")
        scores_b = scoring.calculate_scores(tags_b, "tech")

        single_buf = charts.generate_radar_chart(scores_a, "tech")
        comp_buf = charts.generate_comparison_chart(scores_a, scores_b, "tech")

        self.assertTrue(single_buf.read().startswith(b"\x89PNG"))
        self.assertTrue(comp_buf.read().startswith(b"\x89PNG"))


if __name__ == "__main__":
    unittest.main()
