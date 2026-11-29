import json
import unittest

from searchtweets import gen_request_parameters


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
