from django.http.response import HttpResponse
from django.shortcuts import redirect, render
from django.views import View

from .service_queue import service_queue


class WelcomeView(View):
    def get(self, request, *args, **kwargs):
        return HttpResponse('<h2>Welcome to the Hypercar Service!</h2>')


class MenuView(View):
    def get(self, request, *args, **kwargs):
        return render(request, 'tickets/menu.html')


class GetTicketView(View):
    def get(self, request, service, *args, **kwargs):
        ticket_number, waiting_minutes = service_queue.issue_ticket(service)
        return render(
            request,
            'tickets/ticket.html',
            {
                'ticket_number': ticket_number,
                'waiting_minutes': waiting_minutes,
            },
        )


class ProcessingView(View):
    def get(self, request, *args, **kwargs):
        return render(
            request,
            'tickets/processing.html',
            {'queue_lengths': service_queue.queue_lengths()},
        )

    def post(self, request, *args, **kwargs):
        service_queue.process_next()
        return redirect('/next')


class NextView(View):
    def get(self, request, *args, **kwargs):
        return render(
            request,
            'tickets/next.html',
            {'current_ticket': service_queue.current_ticket()},
        )
