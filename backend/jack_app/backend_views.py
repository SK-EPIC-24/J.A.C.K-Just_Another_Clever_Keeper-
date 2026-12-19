from django.shortcuts import render

def backend_console(request):
    return render(request, "backend_console.html")
