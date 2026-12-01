
import apache_beam as beam
import json

from apache_beam.options.pipeline_options import PipelineOptions


class ValidateTransaction(beam.DoFn):

    def process(self, message):
        try:
            record = json.loads(message.decode("utf-8"))

            if (
                record.get("transaction_id")
                and float(record.get("amount", 0)) > 0
            ):
                yield record
            else:
                yield beam.pvalue.TaggedOutput("invalid", record)

        except Exception as error:
            yield beam.pvalue.TaggedOutput(
                "invalid",
                {
                    "raw_message": message.decode("utf-8", errors="replace"),
                    "error": str(error)
                }
            )


def run():
    options = PipelineOptions(
        streaming=True,
        project="srigcpde9-org",
        region="us-central1"
    )

    with beam.Pipeline(options=options) as p:

        messages = (
            p
            | "Read PubSub" >> beam.io.ReadFromPubSub(
                subscription="projects/srigcpde9-org/subscriptions/transactions-sub"
            )
        )

        results = (
            messages
            | "Validate" >> beam.ParDo(
                ValidateTransaction()
            ).with_outputs("invalid", main="valid")
        )

        valid_records = results.valid
        invalid_records = results.invalid


if __name__ == "__main__":
    run()
