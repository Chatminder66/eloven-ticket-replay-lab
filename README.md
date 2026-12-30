# Ticket replay lab

A help desk accepts a create-ticket request. The network drops the response. A worker retries the email and this time its AI classifier picks a different queue. Should that create another ticket?

Run a seven-event simulation with **Python 3.10+** and the standard library. All events are synthetic. No API keys, email accounts, model calls or network access are needed.

```sh
python3 replay.py
python3 -m unittest -v
```

## Expected results

| Delivery | Observation | Decision |
| --- | --- | --- |
| 1 | Ticket saved, acknowledgment lost | Simulate a timeout |
| 2 | Same mailbox, message and route | Reuse the existing ticket |
| 3 | Same message, changed classification | Flag for review and keep the first route |
| 4 | New message ID | Create a second ticket |
| 5 | Same message ID in a separate mailbox | Create a third ticket |
| 6 | Missing message ID | Hold for review |
| 7 | Unknown destination | Hold for review |

The result is **three tickets**. Only two requests returned a creation receipt. Counting successful responses alone would miss the first write. The nine tests include 100 identical deliveries, a new attempt after a failed validation and a replay against a receiver that kept its state.

## Try a change

Edit the route on delivery 2 in `DEMO` and run the simulation again. Then give that event a fresh message ID. Compare the ticket count and the review flags. The example uses a stable mailbox and message ID as the key. An AI prediction can change, so it stays out of that key.

## Adapting the exercise

- Choose a stable ID from the source provider and scope it to an immutable account ID. Decide whether replies should create tickets or update an existing conversation.
- Enforce uniqueness at the destination with an atomic operation. If the provider has an idempotency key, check its retention period against your retry window.
- When a remote write has an unknown outcome and the destination has no deduplication support, reconcile by external reference or ask an operator to check before resending.
- Give separate side effects such as acknowledgments and notifications their own delivery records. Monitor unresolved events and changed classifications.

This single-process example simulates a receiver with a dictionary. It loses state on exit, has no concurrency guarantees, and simulates model outputs with fixed labels. It does not evaluate a live vendor or claim exactly-once execution. The tests cover the example only.

Built by [Eloven](https://eloven.ai/). For context, see [how a support inbox turns into routed tasks](https://eloven.ai/work/ai-support-ticket-routing/). This exercise is a standalone teaching example. It contains no customer data or implementation code.
