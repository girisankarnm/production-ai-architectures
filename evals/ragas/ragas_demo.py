import os
from openai import OpenAI
from ragas import EvaluationDataset, SingleTurnSample, evaluate
from ragas.llms import llm_factory
from ragas.metrics import Faithfulness, LLMContextPrecisionWithReference, LLMContextRecall
from ragas.run_config import RunConfig
# Judge LLM using Gemini via Google's OpenAI-compatible endpoint
client = OpenAI(
    api_key=os.environ["GOOGLE_API_KEY"],
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)
evaluator_llm = llm_factory("gemini-3.1-flash-lite", client=client)

samples = [
    # 1. Healthy pass: grounded answer, clean retrieval
    SingleTurnSample(
        user_input="What is the free cancellation window for domestic tour bookings?",
        retrieved_contexts=[
            "Domestic tour bookings can be canceled free of charge up to 48 hours before departure.",
            "Refunds are processed back to the original payment method within 5 business days.",
        ],
        response="Domestic tour bookings can be canceled for free up to 48 hours before departure.",
        reference="Free cancellation is allowed up to 48 hours before departure for domestic tours.",
    ),
    # 2. Hallucination: retriever worked, generator invented extra claims
    SingleTurnSample(
        user_input="What is the baggage allowance on the airport shuttle?",
        retrieved_contexts=[
            "Each passenger is allowed one checked bag up to 20 kg and one carry-on bag.",
        ],
        response="Each passenger gets two 25 kg checked bags and a complimentary lounge pass.",
        reference="Each passenger is allowed one checked bag up to 20 kg and one carry-on bag.",
    ),
    # 3. Ranking / noise problem: right chunk is buried behind irrelevant chunks
    SingleTurnSample(
        user_input="When are EU ETS carbon surcharges invoiced?",
        retrieved_contexts=[
            "Our regional office opens at 9:00 AM CET on weekdays.",
            "Charter party templates are stored in the document vault under Legal.",
            "EU ETS carbon surcharges are invoiced quarterly within 15 days of quarter-end.",
        ],
        response="EU ETS carbon surcharges are invoiced quarterly within 15 days of quarter-end.",
        reference="EU ETS carbon surcharges are invoiced quarterly within 15 days of quarter-end.",
    ),
    # 4. Retrieval miss (low recall): context is missing a key fact needed for the full answer
    SingleTurnSample(
        user_input="What happens if a flight is delayed over 4 hours?",
        retrieved_contexts=[
            "Passengers delayed over 4 hours receive a meal voucher.",
        ],
        response="If a flight is delayed over 4 hours, you receive a meal voucher.",
        reference="Passengers delayed over 4 hours receive a meal voucher and complimentary hotel accommodation.",
    ),
]

dataset = EvaluationDataset(samples=samples)

result = evaluate(
    dataset=dataset,
    metrics=[
        Faithfulness(),
        LLMContextPrecisionWithReference(),
        LLMContextRecall(),
    ],
    llm=evaluator_llm,
    raise_exceptions=True,
    run_config=RunConfig(max_workers=1, timeout=30, max_retries=2),
)

df = result.to_pandas()
print(df[["faithfulness", "llm_context_precision_with_reference", "context_recall"]].round(2))

