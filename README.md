
-----

# Real-Time Customer 360 & Engagement Prototype

This project is a real-time data pipeline built with **Pathway** and **LangChain**. It simulates a bank's Customer 360 system, ingesting a live stream of transactions, identifying key events (like card declines or large deposits), and triggering personalized, AI-generated customer messages in real-time.

## Features

  * **Real-time Ingestion:** Watches a folder for new transaction CSVs.
  * **Live 360 Profile:** Enriches the live transaction stream by joining it with static customer data.
  * **AI-Powered Triggers:** Uses three distinct triggers (Card Decline, Large Deposit, Risky Transfer) to identify events.
  * **Grounded LLM Messages:** Calls a Google Gemini model via LangChain to generate a unique, personalized message for each triggered event.
  * **Latency Measurement:** Calculates and displays the event-to-action latency for each alert.

## How to Run This Project

This project is managed using `uv`. You will need two terminals open.

### 1\. Setup & Installation

Before running, you must install the dependencies and set up your API key.

1.  **Install Dependencies:**
    From your project's root directory, run `uv sync` to install all libraries listed in your `pyproject.toml` into the virtual environment.

    ```bash
    uv sync
    ```

2.  **Set Your API Key:**
    This app uses the Google Gemini API. You must set your API key as an environment variable in .env file

    ```bash
    GOOGLE_API_KEY="YOUR_API_KEY_HERE"
    ```

-----

### 2\. Running the Prototype

**Terminal 1: Start the Application**

In your first terminal, run the main app. The app will start, initialize the LLM chains, and then wait for new files to appear.

```bash
uv run python app.py
```

You should see the following output, indicating the app is ready:

```
Initializing Large Deposit LLM chain... 💰
Initializing Card Decline LLM chain... 🚨
Initializing Risky Transfer LLM chain... 🚩
Starting pipeline... 🚀
Watching for new files in './data_input' folder...
✅ Real-time join is active.
✅ Triggers are armed.
-----------------------------------------------------
Monitoring for triggered events...
-----------------------------------------------------
```

-----

**Terminal 2: Simulate the Live Data Stream**

Once the app is "Monitoring," go to your second terminal to simulate a live feed of transactions.

1.  **Trigger the First Batch:**
    Copy the first transaction file from `data_source` into `data_input`.

    ```bash
    cp data_source/transactions_batch_1.csv data_input/
    ```

2.  **Trigger the Second Batch:**
    Wait a few seconds, then copy the second file.

    ```bash
    cp data_source/transactions_batch_2.csv data_input/
    ```

-----

### 3\. What to Expect

When you copy the files in Terminal 2, you will see new output **in Terminal 1** almost immediately.

  * After copying `transactions_batch_1.csv`, you will see the **LLM-generated Card Decline** message.
  * After copying `transactions_batch_2.csv`, you will see the **LLM-generated Large Deposit** and **Risky Transfer** messages.

The output will look like this, with a different personalized message for each event:

```
{'alert': pw.Json({'alert': '🚨 [LLM DECLINE] for Charlie Lee (ID: c1003)', 'personalized_message': "Hi Charlie, we've just declined a transaction of $50.00 at 'Coffee Shop'. If this wasn't you, please lock your card in the app immediately.", 'event_time': '2025-10-22T10:02:00Z', 'action_time': '2025-10-23T09:30:15.123456+00:00', 'latency_ms': '... ms'})}

{'alert': pw.Json({'alert': '💰 [LLM ENGAGEMENT] for David Brown (ID: c1004)', 'personalized_message': 'Hello David, congrats on the recent deposit of $25,000.00. We wanted to let you know you may be eligible for new investment opportunities with us.', 'event_time': '2025-10-22T11:00:00Z', 'action_time': '2025-10-23T09:30:20.456789+00:00', 'latency_ms': '... ms'})}


```

Here's the "Future Additions" section you can append to your `README.MD` file.

---

## Future Additions

This prototype provides a solid foundation. Here are the logical next steps to move it toward a production-grade system:

* **REST API / Message Queue:** Replace the `print()` output with a proper API endpoint (using **FastAPI** or **Flask**) or a message queue (like **Kafka** or **RabbitMQ**). This would allow other microservices (a notification service, an agent dashboard, etc.) to consume the alerts.

* **RAG System:** Implement a full Retrieval-Augmented Generation (RAG) system.
    * **Live Indexing:** Use Pathway to create a live vector index of customer support logs, CRM notes, and product manuals[cite: 33].
    * **Grounded Answers:** When a trigger fires, the LLM can query this index to get *deep context* (e.g., "Has this customer called about fraud before?") before generating its message.

* **Human-in-the-Loop (HITL):** For high-risk alerts (like "Risky Transfer"), route the generated message to a human agent's dashboard for approval before sending it to the customer[cite: 99].

* **Stateful Features:** Go beyond simple triggers by building stateful features, such as:
    * **Windowed Aggregations:** Track a customer's 7-day spending velocity to spot anomalies[cite: 56].
    * **Churn Risk Scoring:** Incrementally update a "churn risk" score based on streaming events (e.g., a stopped paycheck, a transfer to a competitor bank)[cite: 66].

* **Asynchronous LLM Calls:** Move the LLM calls to an asynchronous task queue (using **kafka**, **RQ** etc) to prevent a slow API call from blocking the main data processing pipeline. This ensures the streaming part remains "real-time" even if the AI is slow.