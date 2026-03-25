from django.shortcuts import render, get_object_or_404, redirect
from django.http import HttpResponseForbidden
from django.contrib.auth.decorators import login_required

from .models import MessageThread, Message


@login_required
def chat_home(request):
    if request.user.role == "HOMEOWNER":
        threads = MessageThread.objects.filter(
            homeowner__user=request.user
        ).select_related("booking", "provider").order_by("-created_at")

    elif request.user.role == "PROVIDER":
        threads = MessageThread.objects.filter(
            provider__user=request.user
        ).select_related("booking", "homeowner").order_by("-created_at")

    else:
        threads = MessageThread.objects.none()

    return render(request, "chat/chat_home.html", {"threads": threads})


@login_required
def chat_thread(request, thread_id):
    thread = get_object_or_404(MessageThread, id=thread_id)

    if (
        thread.homeowner.user != request.user and
        thread.provider.user != request.user
    ):
        return HttpResponseForbidden("You are not allowed to view this thread.")

    messages = thread.messages.select_related("sender_user").all().order_by("sent_at")

    return render(request, "chat/chat_thread.html", {
        "thread": thread,
        "messages": messages,
    })


@login_required
def send_message(request):
    if request.method != "POST":
        return HttpResponseForbidden("Invalid request method.")

    thread_id = request.POST.get("thread_id")
    body = request.POST.get("body", "").strip()

    thread = get_object_or_404(MessageThread, id=thread_id)

    if (
        thread.homeowner.user != request.user and
        thread.provider.user != request.user
    ):
        return HttpResponseForbidden("You are not allowed to send messages in this thread.")

    if body:
        Message.objects.create(
            thread=thread,
            sender_user=request.user,
            body=body
        )

    return redirect("chat_thread", thread_id=thread.id)