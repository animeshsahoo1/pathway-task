import pathway as pw
import time
from datetime import datetime, timezone
from llm_bot import (
    initialize_deposit_chain, 
    initialize_decline_chain, 
    initialize_risk_chain
)


deposit_llm_chain = initialize_deposit_chain()
decline_llm_chain = initialize_decline_chain()
risk_llm_chain = initialize_risk_chain()

def main():
    
    class Customer(pw.Schema):
        customer_id: str
        full_name: str
        kyc_status: str
        join_date: str

    class Transaction(pw.Schema):
        transaction_id: str
        customer_id: str
        amount: float
        description: str
        timestamp: str
        status: str

    print("Starting pipeline... 🚀")
    print("Watching for new files in './data_input' folder...")

    customers = pw.io.csv.read(
        "./data_source/customers.csv",
        schema=Customer,
        mode="static"
    )

    transactions_stream = pw.io.csv.read(
        "./data_input",
        schema=Transaction,
        mode="streaming",
        autocommit_duration_ms=1000 # Checks for new files every second
    )

    enriched_transactions = transactions_stream.join(
        customers,
        transactions_stream.customer_id == customers.customer_id
    )

    print("✅ Real-time join is active.")

    #Define Triggers 
    card_declines = enriched_transactions.filter(
        enriched_transactions.status == "DECLINED"
    )
    large_deposits = enriched_transactions.filter(
        (enriched_transactions.amount > 20000) & (enriched_transactions.description == "Large Deposit")
    )
    risky_transfers = enriched_transactions.filter(
        (enriched_transactions.amount < -400) & (enriched_transactions.description == "Risky Transfer")
    )

    print("✅ Triggers are armed.")
    
    def _get_latency(event_time_str):
        """Helper to calculate latency."""
        action_time = datetime.now(timezone.utc)
        try:
            event_time_dt = datetime.fromisoformat(event_time_str.replace('Z', '+00:00'))
            latency_ms = (action_time - event_time_dt).total_seconds() * 1000
        except Exception:
            latency_ms = -1
        return action_time, latency_ms

    def generate_decline_message(timestamp, full_name, customer_id, amount, description):
        llm_input = {
            "customer_name": full_name, 
            "amount": amount, 
            "description": description
        }
        
        if decline_llm_chain:
            try:
                generated_message = decline_llm_chain.invoke(llm_input)
            except Exception as e:
                generated_message = f"LLM CALL FAILED: {e}"
        else:
            generated_message = "LLM DISABLED. [Static Decline Message]"

        action_time, latency_ms = _get_latency(timestamp)
        return {
            "alert": f"🚨 [LLM DECLINE] for {full_name} (ID: {customer_id})",
            "personalized_message": generated_message.strip(),
            "event_time": timestamp,
            "action_time": action_time.isoformat(),
            "latency_ms": f"{latency_ms:.2f} ms"
        }

    def generate_deposit_message(timestamp, full_name, customer_id, amount):
        llm_input = {"customer_name": full_name, "amount": amount}
        
        if deposit_llm_chain:
            try:
                generated_message = deposit_llm_chain.invoke(llm_input)
            except Exception as e:
                generated_message = f"LLM CALL FAILED: {e}"
        else:
            generated_message = "LLM DISABLED. [Static Offer Message]"

        action_time, latency_ms = _get_latency(timestamp)
        return {
            "alert": f"💰 [LLM ENGAGEMENT] for {full_name} (ID: {customer_id})",
            "personalized_message": generated_message.strip(),
            "event_time": timestamp,
            "action_time": action_time.isoformat(),
            "latency_ms": f"{latency_ms:.2f} ms"
        }

    def generate_risk_message(timestamp, full_name, customer_id, amount):
        llm_input = {"customer_name": full_name, "amount": amount}
        
        if risk_llm_chain:
            try:
                generated_message = risk_llm_chain.invoke(llm_input)
            except Exception as e:
                generated_message = f"LLM CALL FAILED: {e}"
        else:
            generated_message = "LLM DISABLED. [Static Risk Message]"

        action_time, latency_ms = _get_latency(timestamp)
        return {
            "alert": f"🚩 [LLM RISK ALERT] for {full_name} (ID: {customer_id})",
            "personalized_message": generated_message.strip(),
            "event_time": timestamp,
            "action_time": action_time.isoformat(),
            "latency_ms": f"{latency_ms:.2f} ms"
        }

    # 1. Apply UDF to 'card_declines, large_deposits, risky_transfers'
    temp_decline_alerts = card_declines.select(
        alert_data=pw.apply(
            generate_decline_message,
            card_declines.timestamp,
            card_declines.full_name,
            card_declines.customer_id,
            card_declines.amount,
            card_declines.description,
        )
    )
    decline_alerts = temp_decline_alerts.select(
        alert=temp_decline_alerts.alert_data
    )

    temp_deposit_alerts = large_deposits.select(
        alert_data=pw.apply(
            generate_deposit_message,
            large_deposits.timestamp,
            large_deposits.full_name,
            large_deposits.customer_id,
            large_deposits.amount,
        )
    )
    deposit_alerts = temp_deposit_alerts.select(
        alert=temp_deposit_alerts.alert_data
    )
    
    temp_risk_alerts = risky_transfers.select(
        alert_data=pw.apply(
            generate_risk_message,
            risky_transfers.timestamp,
            risky_transfers.full_name,
            risky_transfers.customer_id,
            risky_transfers.amount,
        )
    )
    risk_alerts = temp_risk_alerts.select(
        alert=temp_risk_alerts.alert_data
    )


    print("-----------------------------------------------------")
    print("Monitoring for triggered events...")
    print("-----------------------------------------------------")

    pw.io.subscribe(decline_alerts, lambda **kwargs: print(kwargs.get("row")))
    pw.io.subscribe(deposit_alerts, lambda **kwargs: print(kwargs.get("row")))
    pw.io.subscribe(risk_alerts, lambda **kwargs: print(kwargs.get("row")))


    pw.run()


if __name__ == "__main__":
    main()