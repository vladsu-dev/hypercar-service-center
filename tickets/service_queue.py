from collections import deque
from threading import RLock


class ServiceQueue:
    """In-memory customer queues ordered by service priority."""

    # The tuple order is also the order in which tickets are processed.
    SERVICE_TIMES = {
        'change_oil': 2,
        'inflate_tires': 5,
        'diagnostic': 30,
    }
    SERVICE_ORDER = ('change_oil', 'inflate_tires', 'diagnostic')

    def __init__(self):
        self._lock = RLock()
        self._queues = {service: deque() for service in self.SERVICE_ORDER}
        self._last_ticket_number = 0
        self._current_ticket = None

    def issue_ticket(self, service):
        """Return the new ticket number and its estimated waiting time."""
        if service not in self._queues:
            raise ValueError(f'Unknown service: {service}')

        with self._lock:
            waiting_minutes = 0
            for queued_service in self.SERVICE_ORDER:
                waiting_minutes += (
                    len(self._queues[queued_service])
                    * self.SERVICE_TIMES[queued_service]
                )
                if queued_service == service:
                    break

            self._last_ticket_number += 1
            ticket_number = self._last_ticket_number
            self._queues[service].append(ticket_number)
            return ticket_number, waiting_minutes

    def process_next(self):
        """Pop the highest-priority waiting ticket and make it current."""
        with self._lock:
            for service in self.SERVICE_ORDER:
                if self._queues[service]:
                    self._current_ticket = self._queues[service].popleft()
                    break
            else:
                # Clicking the button with an empty queue clears the display.
                self._current_ticket = None
            return self._current_ticket

    def current_ticket(self):
        with self._lock:
            return self._current_ticket

    def reset(self):
        """Clear all queues (used by tests and for a fresh start)."""
        with self._lock:
            self._queues = {service: deque() for service in self.SERVICE_ORDER}
            self._last_ticket_number = 0
            self._current_ticket = None

    def queue_lengths(self):
        with self._lock:
            return {
                service: len(self._queues[service])
                for service in self.SERVICE_ORDER
            }


service_queue = ServiceQueue()
