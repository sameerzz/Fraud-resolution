def build_chain(prompt, llm, tools):
    return prompt | llm.bind_tools(tools)
