from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404, redirect, render
from .forms import EntryForm, TopicForm
from .models import Entry, Topic


def index(request):
    """Página princiapl da learning_logs."""
    return render(request, 'learning_logs/index.html')


@login_required
def topics(request):
    """Mostra todos os assuntoss"""
    topics = Topic.objects.filter(owner=request.user).order_by("date_added")
    context = {"topics": topics}
    return render(request, 'learning_logs/topics.html', context)


@login_required
def new_topic(request):
    """Cria um novo tópico."""
    if request.method == "POST":
        form = TopicForm(request.POST)
        if form.is_valid():
            topic = form.save(commit=False)
            topic.owner = request.user
            topic.save()
            return redirect("topic", topic_id=topic.pk)
    else:
        form = TopicForm()

    return render(request, "learning_logs/new_topic.html", {"form": form})


@login_required
def topic(request, topic_id):
    """Mostra um tópico e todas as suas anotações."""
    topic = get_object_or_404(Topic, id=topic_id, owner=request.user)
    if request.method == "POST":
        form = EntryForm(request.POST)
        if form.is_valid():
            entry = form.save(commit=False)
            entry.topic = topic
            entry.save()
            return redirect("topic", topic_id=topic_id)
    else:
        form = EntryForm()

    entries = Entry.objects.filter(topic=topic).order_by("-date_added")
    context = {"topic": topic, "entries": entries, "form": form}
    return render(request, "learning_logs/topic.html", context)


@login_required
def edit_entry(request, topic_id, entry_id):
    """Edita uma anotação pertencente ao tópico."""
    entry = get_object_or_404(
        Entry,
        id=entry_id,
        topic_id=topic_id,
        topic__owner=request.user,
    )
    if request.method == "POST":
        form = EntryForm(request.POST, instance=entry)
        if form.is_valid():
            form.save()
            return redirect("topic", topic_id=topic_id)
    else:
        form = EntryForm(instance=entry)

    return render(
        request,
        "learning_logs/edit_entry.html",
        {"entry": entry, "topic": entry.topic, "form": form},
    )