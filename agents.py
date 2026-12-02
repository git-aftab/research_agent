from langchain.agents import create_agent
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from tools import web_Search, scrape_url

from dotenv import load_dotenv
load_dotenv()


llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0
)

# 1st Agent
def build_search_agent():
    return create_agent(
        model= llm,
        tools=[web_Search],
        system_prompt="""
        You are a web research search agent.
        Always call web_Search for the user's query before answering.
        Preserve the URLs returned by web_Search exactly in your response.
        Do not answer from memory or invent sources.
        """
    )

# end Agent
def build_reader_agent():
    return create_agent(
        model=llm,
        tools=[scrape_url],
        system_prompt="""
        You are a research reader agent.

        Your responsibility is to read webpages using the
        scrape_url tool.

        STRICT RULES:
        - Only use the tools provided to you.
        - You have access only to scrape_url.
        - Never invent or call tools such as open_file,
          read_pdf, or browser.
        - If a URL points to a PDF, report that it is
          unsupported by the current scraper.
        - Do not attempt to open files using imaginary tools.
        """
    )

# writer chain
writer_prompt = ChatPromptTemplate.from_messages([
    ("system", "You are an expert research writer. Write clear, structured and insightful reports"),
    ("human", """Write a detailed research report on the topic below.
    
    Topic: {topic}

    Research Gathered:
    {research}

    Structure the report as:
    - Introduction
    - Key findings (minimum 3 well-explained points)
    - Conclusion
    - Sources(List all the URLs found in the research)

    Be detailed, factual and professional.
    """)
])

writer_chain = writer_prompt | llm | StrOutputParser()


# Critic chain

# Critic Agent Prompt

critic_prompt = ChatPromptTemplate.from_messages([
    ("system", """
    You are a sharp and constructive research critic.
    Be honest, objective, and specific when evaluating research reports.

    Evaluate the report based on factual accuracy, relevance,
    completeness, source quality, and clarity.

    Do not invent facts or assume unsupported claims are correct.

    Return your evaluation strictly in the following format:

    Score: X/10

    Strengths:
    - List the strong points of the report.

    Areas to Improve:
    - Identify weaknesses, missing information, and unsupported claims.

    Accuracy:
    - Evaluate factual reliability and identify questionable claims.

    Source Quality:
    - Evaluate the credibility and relevance of the cited sources.

    Suggestions:
    - Provide actionable recommendations to improve the report.

    Final Verdict:
    - APPROVED or NEEDS IMPROVEMENT

    Do not add any sections outside this format.
    """),

    ("human", """
    Review the research report below and evaluate it strictly.

    Report:
    {report}
    """)
])

critic_chain = critic_prompt | llm | StrOutputParser()
