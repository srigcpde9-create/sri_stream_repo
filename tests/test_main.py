
import json
import unittest

import apache_beam as beam
from apache_beam.testing.test_pipeline import TestPipeline
from apache_beam.testing.util import assert_that, equal_to

from apache_beam.pvalue import TaggedOutput

from apache_beam import Create, ParDo

from apache_beam.options.pipeline_options import PipelineOptions

import sys
import os

sys.path.insert(
    0,
    os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "apache_beam"))
)

from main import ValidateTransaction


class TestValidateTransaction(unittest.TestCase):

    def test_valid_transaction(self):
        valid_message = json.dumps({
            "transaction_id": "TXN001",
            "amount": 500
        }).encode("utf-8")

        with TestPipeline() as p:
            results = (
                p
                | Create([valid_message])
                | ParDo(ValidateTransaction()).with_outputs(
                    "invalid", main="valid"
                )
            )

            assert_that(
                results.valid,
                equal_to([{
                    "transaction_id": "TXN001",
                    "amount": 500
                }])
            )

            assert_that(
                results.invalid,
                equal_to([])
            )

    def test_invalid_transaction(self):
        invalid_message = json.dumps({
            "transaction_id": "TXN002",
            "amount": -100
        }).encode("utf-8")

        with TestPipeline() as p:
            results = (
                p
                | Create([invalid_message])
                | ParDo(ValidateTransaction()).with_outputs(
                    "invalid", main="valid"
                )
            )

            assert_that(results.valid, equal_to([]))

            assert_that(
                results.invalid,
                equal_to([{
                    "transaction_id": "TXN002",
                    "amount": -100
                }])
            )

    def test_invalid_json(self):
        bad_message = b"this is not valid json"

        with TestPipeline() as p:
            results = (
                p
                | Create([bad_message])
                | ParDo(ValidateTransaction()).with_outputs(
                    "invalid", main="valid"
                )
            )

            assert_that(results.valid, equal_to([]))

            assert_that(
                results.invalid,
                equal_to([{
                    "raw_message": "this is not valid json",
                    "error": "Expecting value: line 1 column 1 (char 0)"
                }])
            )


if __name__ == "__main__":
    unittest.main()
