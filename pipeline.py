from agents import build_reader_agent, build_search_agent, writer_chain, critic_chain
from rich import print


def run_research_pipeline(topic: str) -> dict:
    state = {}

    # search agent working
    print("\n" + "="*50)
    print("Step 1 --- Search agent is working...")
    print("\n" + "="*50)

    # Step 1: search_agent
    search_agent = build_search_agent()
    search_result = search_agent.invoke({
        "messages": [("user", f"Find recent, reliable and detailed information about: {topic}")]
    })

    state["search_results"] = search_result['messages'][-1].content

    print("\nSearch Result ", state["search_results"])

    print("\n" + "="*50)
    print("Step 1 --- Reader agent is Scrapping the search results...")
    print("\n" + "="*50)

    # Step 2: Reader agent
    reader_agent = build_reader_agent()
    scrapped_content = reader_agent.invoke({
        "messages": [("user",
                      f"Based on the following search result about '{topic}'"
                      f"Pick the most relevent URL and scrape it for deeper content.\n\n"
                      f"Search Results: \n{state['search_results'][:800]}")]
    })

    state['scrapped_content'] = scrapped_content['messages'][-1].content

    print("\nScrapped Content: \n", state["scrapped_content"])

    # Step 3: Writer Chain
    print("\n" + "="*50)
    print("Step 1 --- Writer Agent is Drafting the report...")
    print("\n" + "="*50)

    research_combined = (
        f"SEARCH RESULTS: \n {state['search_results']}\n\n"
        f"DETAILED SCRAPPED CONTENT: \n {state['scrapped_content']}"
    )

    state['report'] =  writer_chain.invoke({
        "topic": topic,
        "research": research_combined
    })

    print("\n Final Report\n", state["report"])

    print("\n" + "="*50)
    print("Step 1 --- Critic Agent is Reviewing the report...")
    print("\n" + "="*50)

    # Step 4: Critic Chain
    state['feedback'] = critic_chain.invoke({
        "report": state["report"]
    })

    print("\nCritic Output:\n", state["feedback"])

    return state


if __name__ == "__main__":
    topic = input("Enter a research topic: ")
    result = run_research_pipeline(topic)

    print(result)
