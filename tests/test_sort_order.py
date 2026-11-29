import json
import unittest

from searchtweets import gen_request_parameters
from searchtweets.api_utils import gen_params_from_config


class SearchSortOrderTests(unittest.TestCase):
    def test_sort_order_in_search_payload(self):
        for order in ("recency", "relevancy"):
            for stringify in (False, True):
                with self.subTest(order=order, stringify=stringify):
                    payload = gen_request_parameters("QUERY", stringify=stringify, sort_order=order)
                    self.assertEqual(json.loads(payload) if stringify else payload,
                                     {"query": "QUERY", "sort_order": order})

    def test_counts_drop_search_sort_order(self):
        payload = gen_request_parameters("QUERY", granularity="day",
                                         sort_order="recency", stringify=False)
        self.assertEqual(payload, {"query": "QUERY", "granularity": "day"})

    def test_default_search_payload(self):
        self.assertEqual(json.loads(gen_request_parameters("QUERY")), {"query": "QUERY"})

    def test_config_preserves_sort_order_for_search_only(self):
        config = {"query": "QUERY", "sort_order": "relevancy"}
        search = gen_params_from_config(config)
        self.assertEqual(json.loads(search["request_parameters"]),
                         {"query": "QUERY", "sort_order": "relevancy"})

        counts = gen_params_from_config({**config, "granularity": "day"})
        self.assertEqual(json.loads(counts["request_parameters"]),
                         {"query": "QUERY", "granularity": "day"})
