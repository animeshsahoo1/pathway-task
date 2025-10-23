# llm_service.py

import os
from dotenv import load_dotenv
load_dotenv()

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import PromptTemplate
from langchain_core.runnables import RunnableMap
from langchain_core.output_parsers import StrOutputParser

def _create_llm_chain(prompt_template_string, input_variables):
    """
    Helper function to create a standard LLM chain.
    Returns None if initialization fails.
    """
    try:
        llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash", temperature=0.7)
        prompt_template = PromptTemplate.from_template(prompt_template_string)
        
        # Dynamically create the input map based on the variables needed
        input_map = {}
        for var in input_variables:
            # Handle amount formatting to be positive for the LLM
            if var == "amount":
                input_map[var] = lambda x: abs(x["amount"])
            else:
                input_map[var] = lambda x: x[var]

        llm_chain = RunnableMap(input_map) | prompt_template | llm | StrOutputParser()
        return llm_chain
        
    except Exception as e:
        print(f"🚨 FAILED TO INITIALIZE LLM CHAIN. API KEY LIKELY MISSING?")
        print(f"Error: {e}")
        return None

def initialize_deposit_chain():
    """Initializes chain for large deposit engagement."""
    print("Initializing Large Deposit LLM chain... 💰")
    template = (
        "You are a helpful bank assistant. Write a 2-sentence personalized, "
        "friendly text message for our customer, {customer_name}, who just "
        "received a large deposit of ${amount:,.2f}. "
        "Subtly mention they may be eligible for new investment opportunities."
    )
    return _create_llm_chain(template, ["customer_name", "amount"])

def initialize_decline_chain():
    """Initializes chain for card decline alerts."""
    print("Initializing Card Decline LLM chain... 🚨")
    template = (
        "You are a bank security AI. Write a 2-sentence, clear, and urgent "
        "customer alert for {customer_name}. Their card was just DECLINED "
        "for a transaction of ${amount:,.2f} at '{description}'. "
        "Ask them to verify if this was them and, if not, to lock their card immediately."
    )
    # This prompt needs 'description' in addition to the others
    return _create_llm_chain(template, ["customer_name", "amount", "description"])

def initialize_risk_chain():
    """Initializes chain for risky transfer alerts."""
    print("Initializing Risky Transfer LLM chain... 🚩")
    template = (
        "You are a bank security AI. Write a 2-sentence, clear, and urgent "
        "customer alert for {customer_name}. We have detected a "
        "potentially risky transfer of ${amount:,.2f} from their account. "
        "Ask them to urgently verify this transaction in their banking app."
    )
    return _create_llm_chain(template, ["customer_name", "amount"])