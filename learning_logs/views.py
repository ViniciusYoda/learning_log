from django.shortcuts import render

def index(request):
    """Página princiapl da learning_logs."""
    return render(request, 'learning_logs/index.html')