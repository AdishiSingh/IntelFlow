import os
from typing import TypedDict, Annotated
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langgraph.graph import StateGraph, START, END


import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0.1,
    api_key=api_key
)

class ResearchState(TypedDict):
    raw_input: str

    market_analyst_text: str
    competitor_analyst_text: str
    customer_analyst_text: str
    risk_analyst_text: str
    dashboard_data: dict
    
    final_text: str

def market_analyst_node(state: ResearchState) -> dict:
    prompt = f"""
    You are a senior market research analyst.

    Analyze the following research topic from a market perspective.

    Research Topic:
    {state['raw_input']}

    Focus on the following areas:
    1. Market overview and current landscape.
    2. Major market trends and developments.
    3. Growth opportunities and emerging segments.
    4. Factors driving market demand.
    5. Future market outlook.

    Instructions:
    - Provide detailed and meaningful insights.
    - Explain why the identified trends and opportunities matter.
    - Avoid generic statements.
    - Do not invent market statistics, figures, or facts.
    - If reliable information is unavailable, clearly mention the limitation.

    Return your analysis with clear headings and bullet points.
    Do not analyze individual competitors or customer feedback in detail.
    """

    response = llm.invoke(prompt)
    return {"market_analyst_text": response.content.strip()[:2500]}

def competitor_analyst_node(state: ResearchState) -> dict:
    prompt = f"""
    You are a professional competitive intelligence analyst.

    Analyze the following research topic from a competitor perspective.

    Research Topic:
    {state['raw_input']}

    Focus on the following areas:
    1. Identify major competitors or competing alternatives, where possible.
    2. Analyze their products, services, and business strategies.
    3. Identify their competitive strengths and weaknesses.
    4. Compare their market positioning and differentiation.
    5. Identify gaps in existing competitor offerings.
    6. Highlight potential opportunities for new entrants or businesses.

    Instructions:
    - Provide specific and relevant competitor insights.
    - Distinguish between established facts and assumptions.
    - Do not invent company names, market shares, or competitor strategies.
    - If specific competitor information is unavailable, state this clearly.
    - Avoid repeating general market trends.

    Return your analysis with clear headings and bullet points.
    """

    response = llm.invoke(prompt)
    return {"competitor_analyst_text": response.content.strip()[:2500]}


def customer_analyst_node(state: ResearchState) -> dict:
    prompt = f"""
    You are an experienced customer research and consumer behavior analyst.

    Analyze the following research topic from a customer perspective.

    Research Topic:
    {state['raw_input']}

    Focus on the following areas:
    1. Identify potential target customer segments.
    2. Understand customer needs and expectations.
    3. Identify common customer pain points and challenges.
    4. Analyze factors influencing customer purchasing decisions.
    5. Identify unmet customer needs and market gaps.
    6. Suggest ways businesses can improve customer experience.

    Instructions:
    - Focus on realistic customer behavior and needs.
    - Explain the reasoning behind your observations.
    - Clearly distinguish potential customer insights from verified feedback.
    - Do not fabricate customer reviews, surveys, or statistics.
    - Avoid repeating general market and competitor analysis.

    Return your analysis with clear headings and bullet points.
    """

    response = llm.invoke(prompt)
    return {"customer_analyst_text": response.content.strip()[:2500]}


def risk_analyst_node(state: ResearchState) -> dict:
    prompt = f"""
    You are a professional business risk and strategic risk analyst.

    Analyze the following research topic to identify potential risks and challenges.

    Research Topic:
    {state['raw_input']}

    Focus on the following areas:
    1. Market and industry-related risks.
    2. Financial and operational challenges.
    3. Regulatory and legal considerations.
    4. Technological and infrastructure risks.
    5. Competitive threats and barriers to entry.
    6. Potential future uncertainties.
    7. Practical risk mitigation strategies.

    Instructions:
    - Explain why each risk matters.
    - Where possible, classify risks as High, Medium, or Low.
    - Suggest practical ways to reduce or manage each risk.
    - Do not present assumptions as confirmed facts.
    - Avoid repeating the general market analysis.

    Return your analysis with clear headings and bullet points.
    """

    response = llm.invoke(prompt)
    return {"risk_analyst_text": response.content.strip()[:2500]}

def report_generator_node(state: ResearchState) -> dict:
    prompt = f"""
    You are a senior business research consultant responsible for
    preparing a comprehensive research and intelligence report.

    Your task is to combine the findings of four specialized analysts
    into one well-structured, insightful and actionable report.

    ORIGINAL RESEARCH TOPIC:
    {state['raw_input']}

    MARKET ANALYSIS:
    {state['market_analyst_text']}

    COMPETITOR ANALYSIS:
    {state['competitor_analyst_text']}

    CUSTOMER ANALYSIS:
    {state['customer_analyst_text']}

    RISK ANALYSIS:
    {state['risk_analyst_text']}

    REPORT GENERATION INSTRUCTIONS:

    1. Review all four analyses carefully.
    2. Combine related findings and remove repetitive information.
    3. Identify important connections between market opportunities,
       competitor gaps, customer needs and potential risks.
    4. Preserve important insights from every analyst.
    5. Do not introduce facts, statistics or company information
       that are not present in the supplied analyses.
    6. If the analysts provide conflicting observations, mention
       the disagreement instead of choosing an unsupported conclusion.
    7. Distinguish between established information and assumptions.
    8. Provide practical recommendations based on the combined findings.

    USE THE FOLLOWING REPORT STRUCTURE:

    # Executive Summary
    Provide a concise overview of the research findings.

    # 1. Market Overview
    Summarize important market trends, developments and opportunities.

    # 2. Competitive Landscape
    Explain the competitive environment, major players and market gaps.

    # 3. Customer Insights
    Summarize target customers, their needs, expectations and pain points.

    # 4. Risk Assessment
    Highlight major risks and challenges along with possible mitigation
    strategies.

    # 5. Key Findings
    Present the most important insights obtained by combining all
    four analyses.

    # 6. Strategic Recommendations
    Suggest practical and actionable steps based on the findings.

    # 7. Final Conclusion
    Provide an overall assessment of the research topic.

    Keep the report professional, clear, detailed and easy to understand.
    Use headings, bullet points and numbered recommendations wherever
    appropriate.

    Return only the final research report.
    IMPORTANT OUTPUT LIMITS:
    - Keep the complete report under 900 words.
    - Keep the executive summary under 100 words.
    - Include only the most important insights from each analyst.
    - Avoid repeating information across sections.
    - Keep strategic recommendations concise and actionable.
    - Do not unnecessarily expand explanations.
    """

    response = llm.invoke(prompt)

    return {"final_text": response.content.strip()}



import json

def dashboard_generator_node(state: ResearchState) -> dict:
    prompt = f"""
    You are an expert business intelligence analyst and
    data visualization specialist.

    Your task is to convert the following research report
    into structured data for an interactive business dashboard.

    RESEARCH REPORT:
    {state['final_text']}

    Generate dashboard data with the following JSON structure:

    {{
        "dashboard_title": "Short descriptive title",
        "executive_summary": "A concise summary of the findings",

        "key_insights": [
            {{
                "title": "Insight title",
                "description": "Brief explanation",
                "importance": "High"
            }}
        ],

        "market_opportunities": [
            {{
                "name": "Opportunity name",
                "description": "Brief explanation"
            }}
        ],

        "competitor_insights": [
            {{
                "name": "Competitor or alternative",
                "strength": "Main strength",
                "weakness": "Main weakness"
            }}
        ],

        "customer_insights": [
            {{
                "title": "Customer insight",
                "description": "Brief explanation"
            }}
        ],

        "risk_overview": [
            {{
                "risk": "Risk name",
                "severity": "High",
                "mitigation": "Possible mitigation"
            }}
        ],

        "strategic_recommendations": [
            {{
                "title": "Recommendation",
                "description": "Action to take"
            }}
        ]
    }}

    Instructions:
    - Extract information only from the supplied research report.
    - Do not invent statistics, scores, percentages or facts.
    - Do not create fictional competitor names.
    - Use High, Medium or Low only when the report supports
      a meaningful importance or severity classification.
    - If information is unavailable, return an empty list
      for that section.
    - Keep descriptions concise and dashboard-friendly.
    - Return valid JSON only, without Markdown code fences.
    """

    response = llm.invoke(prompt)

    dashboard_data = json.loads(response.content.strip())

    return {"dashboard_data": dashboard_data}


# Create the graph
builder = StateGraph(ResearchState)

# Add all nodes
builder.add_node("Market Analyst Node", market_analyst_node)
builder.add_node("Competitor Analyst Node", competitor_analyst_node)
builder.add_node("Customer Analyst Node", customer_analyst_node)
builder.add_node("Risk Analyst Node", risk_analyst_node)
builder.add_node("Report Generator Node", report_generator_node)
builder.add_node("Dashboard Generator Node", dashboard_generator_node)

# Start all four analyst nodes in parallel
builder.add_edge(START, "Market Analyst Node")
builder.add_edge(START, "Competitor Analyst Node")
builder.add_edge(START, "Customer Analyst Node")
builder.add_edge(START, "Risk Analyst Node")

# Wait for ALL four analysts before generating the report
builder.add_edge(
    [
        "Market Analyst Node",
        "Competitor Analyst Node",
        "Customer Analyst Node",
        "Risk Analyst Node"
    ],
    "Report Generator Node"
)

# Generate dashboard after the research report
builder.add_edge("Report Generator Node", "Dashboard Generator Node")

# End the workflow after dashboard generation
builder.add_edge("Dashboard Generator Node", END)

# Compile the graph
app = builder.compile()

if __name__ == "__main__":

    initial_state = {
        "raw_input": "Analyze the Indian electric vehicle market for a startup planning to launch an affordable electric scooter."
    }

    result = app.invoke(initial_state)

    print("\n========== FINAL RESEARCH REPORT ==========\n")
    print(result["final_text"])

    print("\n========== DASHBOARD DATA ==========\n")
    print(result["dashboard_data"])