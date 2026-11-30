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

    def test_explicit_counts_endpoint_without_granularity_drops_sort_order(self):
        for endpoint in ("https://api.twitter.com/2/tweets/counts/recent",
                         "https://api.twitter.com/2/tweets/counts/all"):
            with self.subTest(endpoint=endpoint):
                config = {"query": "QUERY", "sort_order": "relevancy", "endpoint": endpoint}
                params = gen_params_from_config(config)
                self.assertEqual(params["endpoint"], endpoint)
                self.assertEqual(json.loads(params["request_parameters"]), {"query": "QUERY"})

    def test_counts_in_search_endpoint_query_string_does_not_drop_sort_order(self):
        endpoint = "https://api.twitter.com/2/tweets/search/all?label=/tweets/counts/"
        params = gen_params_from_config({
            "query": "QUERY", "sort_order": "recency", "endpoint": endpoint,
        })
        self.assertEqual(json.loads(params["request_parameters"]),
                         {"query": "QUERY", "sort_order": "recency"})
