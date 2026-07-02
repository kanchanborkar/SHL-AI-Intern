from fastapi import FastAPI
from models.chat import ChatRequest, ChatResponse, Recommendation
from services.catalog_service import load_catalog, search_assessments

app = FastAPI(
    title="SHL AI Assessment Recommender",
    version="1.0.0"
)


@app.get("/")
def home():
    return {"message": "SHL AI Assessment Recommender API is running"}


@app.get("/health")
def health():
    return {"status": "ok"}


def find_assessment_by_name(name: str):
    catalog = load_catalog()
    name_lower = name.strip().lower()

    for item in catalog:
        if item["name"].strip().lower() == name_lower:
            return item

    for item in catalog:
        if name_lower in item["name"].lower():
            return item

    return None


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    last_message = request.messages[-1].content.strip()
    message_lower = last_message.lower()

    off_topic_words = [
        "salary",
        "legal",
        "resume",
        "interview tips",
        "food",
        "weather"
    ]

    if any(word in message_lower for word in off_topic_words):
        return ChatResponse(
            reply="I can only help with SHL assessment recommendations and comparisons.",
            recommendations=[],
            end_of_conversation=False
        )

    if len(last_message.split()) <= 4:
        return ChatResponse(
            reply="Could you share the role, skills to assess, and seniority level?",
            recommendations=[],
            end_of_conversation=False
        )

    refinement_words = ["actually", "add", "include", "also", "change", "instead"]

    if any(word in message_lower for word in refinement_words):
        combined_context = " ".join(
            message.content
            for message in request.messages
            if message.role == "user"
        )

        results = search_assessments(combined_context, limit=5)

        recommendations = [
            Recommendation(
                name=item["name"],
                url=item["url"],
                test_type=item.get("test_type")
            )
            for item in results
        ]

        return ChatResponse(
            reply="I updated the shortlist based on your latest refinement.",
            recommendations=recommendations,
            end_of_conversation=False
        )

    if "compare" in message_lower:
        comparison_text = last_message.lower().replace("compare", "").strip()
        comparison_text = comparison_text.replace("?", "").replace(".", "")

        if " and " in comparison_text:
            first_name, second_name = comparison_text.split(" and ", 1)

            first = find_assessment_by_name(first_name)
            second = find_assessment_by_name(second_name)

            if first and second:
                return ChatResponse(
                    reply=(
                        f"Comparison:\n\n"
                        f"{first['name']} is designed for practical, role-based skill evaluation.\n\n"
                        f"{second['name']} is designed for evaluating reasoning, learning ability, and problem-solving.\n\n"
                        f"Choose {first['name']} when practical job performance is the priority. "
                        f"Choose {second['name']} when cognitive ability and problem-solving are the priority."
                    ),
                    recommendations=[
                        Recommendation(
                            name=first["name"],
                            url=first["url"],
                            test_type=first.get("test_type")
                        ),
                        Recommendation(
                            name=second["name"],
                            url=second["url"],
                            test_type=second.get("test_type")
                        )
                    ],
                    end_of_conversation=False
                )

        return ChatResponse(
            reply=(
                "Please specify two assessment names to compare. "
                "For example: Compare Coding Simulations and Cognitive Assessments."
            ),
            recommendations=[],
            end_of_conversation=False
        )

    results = search_assessments(last_message, limit=5)

    if not results:
        return ChatResponse(
            reply=(
                "I could not find a suitable SHL assessment. "
                "Please share the role and skills you want to assess."
            ),
            recommendations=[],
            end_of_conversation=False
        )

    recommendations = [
        Recommendation(
            name=item["name"],
            url=item["url"],
            test_type=item.get("test_type")
        )
        for item in results
    ]

    return ChatResponse(
        reply=f"Here are {len(recommendations)} SHL assessments that may match your requirement.",
        recommendations=recommendations,
        end_of_conversation=False
    )