from django.db.models import Avg, Count
from rest_framework import status
from rest_framework.decorators import api_view
from rest_framework.response import Response

from .llm import CATEGORIES, classify_trace, generate_bot_response
from .models import Trace
from .serializers import TraceSerializer


@api_view(["POST"])
def create_trace(request):
    user_message = request.data.get("user_message")
    if not user_message:
        return Response({"error": "user_message is required"}, status=status.HTTP_400_BAD_REQUEST)

    bot_response, response_time_ms = generate_bot_response(user_message)
    category = classify_trace(user_message, bot_response)

    trace = Trace.objects.create(
        user_message=user_message,
        bot_response=bot_response,
        category=category,
        response_time_ms=response_time_ms,
    )

    serializer = TraceSerializer(trace)
    return Response(serializer.data, status=status.HTTP_201_CREATED)


@api_view(["GET"])
def list_traces(request):
    qs = Trace.objects.all()
    category = request.query_params.get("category")
    if category:
        qs = qs.filter(category=category)

    serializer = TraceSerializer(qs, many=True)
    return Response(serializer.data)


@api_view(["GET"])
def analytics(request):
    total = Trace.objects.count()
    by_category = (
        Trace.objects.values("category")
        .annotate(count=Count("id"))
        .order_by("category")
    )
    avg_response = Trace.objects.aggregate(avg=Avg("response_time_ms"))["avg"] or 0

    breakdown = []
    for row in by_category:
        count = row["count"]
        percentage = (count / total * 100) if total else 0
        breakdown.append(
            {
                "category": row["category"],
                "count": count,
                "percentage": round(percentage, 1),
            }
        )

    data = {
        "total_traces": total,
        "breakdown": breakdown,
        "average_response_time_ms": int(avg_response),
        "categories": CATEGORIES,
    }
    return Response(data)

from django.shortcuts import render

# Create your views here.
