import datetime
import json
import os
import tempfile
import unittest
from unittest.mock import patch

from searchtweets import utils


class StreamFilesTest(unittest.TestCase):
    def test_same_second_chunks_preserve_previous_files(self):
        rows = [{"id": i} for i in range(5)]
        instant = datetime.datetime(2026, 1, 2, 3, 4, 5)
        with tempfile.TemporaryDirectory() as directory:
            prefix = os.path.join(directory, "sample")
            first = prefix + "_2026-01-02T03_04_05.json"
            with open(first, "w") as output:
                output.write("previous run")
            with patch.object(utils, "datetime") as clock:
                clock.datetime.utcnow.return_value = instant
                emitted = list(utils.write_result_stream(
                    (row for row in rows), prefix, results_per_file=2))
            self.assertEqual(emitted, rows)
            with open(first) as saved:
                self.assertEqual(saved.read(), "previous run")
            chunks = []
            for filename in sorted(os.listdir(directory)):
                path = os.path.join(directory, filename)
                if path != first:
                    with open(path) as saved:
                        chunks.append([json.loads(line) for line in saved])
            self.assertEqual(chunks, [rows[:2], rows[2:4], rows[4:]])

    def test_new_second_resumes_unsuffixed_names(self):
        first = datetime.datetime(2026, 1, 2, 3, 4, 5)
        with tempfile.TemporaryDirectory() as directory:
            prefix = os.path.join(directory, "sample")
            with patch.object(utils, "datetime") as clock:
                clock.datetime.utcnow.side_effect = [
                    first, first, first + datetime.timedelta(seconds=1)]
                list(utils.write_result_stream(
                    (n for n in range(3)), prefix, results_per_file=1))
            self.assertEqual(sorted(os.listdir(directory)), [
                "sample_2026-01-02T03_04_05.json",
                "sample_2026-01-02T03_04_05_000001.json",
                "sample_2026-01-02T03_04_06.json",
            ])
