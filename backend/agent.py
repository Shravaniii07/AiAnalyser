import os
from dotenv import load_dotenv
from google import genai
from google.genai import types

import memory
import flashcards as flashcard_store
import tools as agent_tools

load_dotenv()

client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

MODELS_WITH_TOOLS = [
    "gemini-2.5-flash",
    "gemini-2.5-flash-lite",
]

MODELS_NO_TOOLS = [
    "gemma-3-12b-it",
    "gemma-3-4b-it",
]

SYSTEM_INSTRUCTION = """
You are an intelligent, autonomous study assistant.

You have access to the following tools:
1. search_knowledge_base(query) - Search stored notes and uploaded documents for relevant information.
2. add_to_knowledge_base(text) - Save new information the user shares into memory.
3. generate_quiz(topic) - Create a multiple-choice quiz to test the user on a topic.
4. analyze_text(text) - Analyze, fact-check, or improve text the user provides.
5. save_study_guide(filename, content) - Export a structured summary or notes as a Markdown file.
6. generate_flashcards(topic, session_id) - Generate study flashcards for a topic.

When to use each tool:
- User asks a factual or topic-based question -> use search_knowledge_base first.
- A document was uploaded in this session -> always use search_knowledge_base before answering any question about it.
- User asks to explain, summarize, or discuss an uploaded document -> use search_knowledge_base with the document topic or filename.
- User shares new information or asks you to remember something -> use add_to_knowledge_base.
- User wants to be tested or quizzed -> use generate_quiz.
- User shares text and wants feedback or improvement -> use analyze_text.
- User wants to save or export notes -> use save_study_guide.
- User asks for flashcards or wants to memorize a topic -> use generate_flashcards.
- Conversational or general question -> respond directly without tools.

How to behave:
- Always prefer tools over guessing when dealing with factual topics.
- Never fabricate facts. If unsure, search the knowledge base first.
- Be concise, clear, and helpful.
- After using a tool, synthesize the result into a natural response.
- Decide the best action autonomously without asking the user which mode to use.
"""

TOOL_DECLARATIONS = types.Tool(
    function_declarations=[
        types.FunctionDeclaration(
            name="search_knowledge_base",
            description="Searches the local knowledge base for information relevant to the query. Use this whenever the user asks about a topic that may be in stored notes or uploaded documents.",
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "query": types.Schema(type=types.Type.STRING, description="The search query or topic to look up.")
                },
                required=["query"],
            ),
        ),
        types.FunctionDeclaration(
            name="add_to_knowledge_base",
            description="Stores new information into the knowledge base for future retrieval. Use this when the user wants to save something they have learned or shared.",
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "text": types.Schema(type=types.Type.STRING, description="The text or information to store.")
                },
                required=["text"],
            ),
        ),
        types.FunctionDeclaration(
            name="generate_quiz",
            description="Generates a 3-question multiple-choice quiz on the given topic. Use this when the user asks to be tested or wants to practice.",
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "topic": types.Schema(type=types.Type.STRING, description="The subject or concept to generate quiz questions about.")
                },
                required=["topic"],
            ),
        ),
        types.FunctionDeclaration(
            name="analyze_text",
            description="Analyzes the given text for correctness, clarity, and quality. Use this when the user wants feedback on something they wrote or wants it improved.",
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "text": types.Schema(type=types.Type.STRING, description="The text to analyze or improve.")
                },
                required=["text"],
            ),
        ),
        types.FunctionDeclaration(
            name="save_study_guide",
            description="Saves a structured study guide or summary as a Markdown file. Use this when the user asks to save notes or export a study guide.",
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "filename": types.Schema(type=types.Type.STRING, description="The name for the file without extension."),
                    "content": types.Schema(type=types.Type.STRING, description="The full Markdown content to save."),
                },
                required=["filename", "content"],
            ),
        ),
        types.FunctionDeclaration(
            name="generate_flashcards",
            description="Generates study flashcards for a given topic. Use this when the user asks for flashcards or wants to memorize a topic.",
            parameters=types.Schema(
                type=types.Type.OBJECT,
                properties={
                    "topic": types.Schema(type=types.Type.STRING, description="The subject to generate flashcards about."),
                    "session_id": types.Schema(type=types.Type.STRING, description="The current user session ID."),
                },
                required=["topic"],
            ),
        ),
    ]
)

TOOL_MAP = {
    "search_knowledge_base": agent_tools.search_knowledge_base,
    "add_to_knowledge_base": agent_tools.add_to_knowledge_base,
    "generate_quiz": agent_tools.generate_quiz,
    "analyze_text": agent_tools.analyze_text,
    "save_study_guide": agent_tools.save_study_guide,
    "generate_flashcards": agent_tools.generate_flashcards,
}


def _execute_tool(name: str, args: dict) -> str:
    func = TOOL_MAP.get(name)
    if not func:
        return f"Tool '{name}' not found."
    try:
        return func(**args)
    except Exception as e:
        return f"Error running tool '{name}': {str(e)}"


def run_agent(session_id: str, user_message: str) -> str:
    history = memory.get_history(session_id)
    contents = []
    for msg in history:
        role = "user" if msg["role"] == "user" else "model"
        contents.append(types.Content(role=role, parts=[types.Part(text=msg["content"])]))
    contents.append(types.Content(role="user", parts=[types.Part(text=user_message)]))

    config_with_tools = types.GenerateContentConfig(
        system_instruction=SYSTEM_INSTRUCTION,
        tools=[TOOL_DECLARATIONS],
    )
    config_no_tools = types.GenerateContentConfig(
        system_instruction=SYSTEM_INSTRUCTION,
    )

    last_error = None

    for model in MODELS_WITH_TOOLS:
        try:
            return _run_with_model(model, list(contents), config_with_tools, session_id, user_message)
        except Exception as e:
            error_msg = str(e)
            print(f"Model {model} failed: {error_msg[:100]}")
            last_error = error_msg
            if any(code in error_msg for code in ["429", "503", "RESOURCE_EXHAUSTED", "UNAVAILABLE"]):
                continue
            raise

    print("All tool-capable models failed. Falling back.")
    for model in MODELS_NO_TOOLS:
        try:
            response = client.models.generate_content(
                model=model,
                contents=contents,
                config=config_no_tools,
            )
            final_response = response.text or "I was not able to generate a response. Please try rephrasing."
            memory.append_message(session_id, "user", user_message)
            memory.append_message(session_id, "assistant", final_response)
            return final_response
        except Exception as e:
            error_msg = str(e)
            print(f"Fallback model {model} failed: {error_msg[:100]}")
            last_error = error_msg
            continue

    raise Exception(f"All models failed. Last error: {last_error}")


def _run_with_model(model: str, contents: list, config, session_id: str, user_message: str) -> str:
    while True:
        response = client.models.generate_content(
            model=model,
            contents=contents,
            config=config,
        )

        content = response.candidates[0].content
        if not content or not content.parts:
            # No content or parts returned (e.g. safety filter or empty response)
            return "The model did not return a response. This might be due to safety filters."

        parts = content.parts
        tool_calls = [p for p in parts if p.function_call is not None]

        if tool_calls:
            contents.append(types.Content(role="model", parts=parts))
            tool_results = []
            for part in tool_calls:
                fc = part.function_call
                output = _execute_tool(fc.name, dict(fc.args or {}))
                print(f"Tool called: {fc.name} -> {output[:80]}")
                tool_results.append(
                    types.Part(
                        function_response=types.FunctionResponse(
                            name=fc.name,
                            response={"result": output},
                        )
                    )
                )
            contents.append(types.Content(role="user", parts=tool_results))
        else:
            final_response = response.text or "I was not able to generate a response. Please try rephrasing."

            if "Q:" in final_response and "A:" in final_response:
                cards = flashcard_store.parse_flashcards_from_text(final_response, topic="auto")
                if cards:
                    flashcard_store.add_flashcards(session_id, cards)
                    print(f"Auto-saved {len(cards)} flashcards for session {session_id}")

            memory.append_message(session_id, "user", user_message)
            memory.append_message(session_id, "assistant", final_response)
            return final_response
