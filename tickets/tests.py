from django.test import SimpleTestCase, TestCase

from .service_queue import ServiceQueue, service_queue


class ServiceQueueTests(SimpleTestCase):
    def setUp(self):
        self.queue = ServiceQueue()

    def test_ticket_number_and_waiting_time(self):
        self.assertEqual(self.queue.issue_ticket('change_oil'), (1, 0))
        self.assertEqual(self.queue.issue_ticket('change_oil'), (2, 2))
        self.assertEqual(self.queue.issue_ticket('inflate_tires'), (3, 4))
        self.assertEqual(self.queue.issue_ticket('diagnostic'), (4, 9))

    def test_priority_order_of_services(self):
        self.queue.issue_ticket('diagnostic')
        self.queue.issue_ticket('inflate_tires')
        self.queue.issue_ticket('change_oil')

        self.assertEqual(self.queue.process_next(), 3)
        self.assertEqual(self.queue.process_next(), 2)
        self.assertEqual(self.queue.process_next(), 1)
        self.assertIsNone(self.queue.process_next())

    def test_unknown_service_is_rejected(self):
        with self.assertRaises(ValueError):
            self.queue.issue_ticket('car_wash')

    def test_queue_lengths(self):
        self.queue.issue_ticket('change_oil')
        self.queue.issue_ticket('diagnostic')
        self.queue.issue_ticket('diagnostic')
        self.assertEqual(
            self.queue.queue_lengths(),
            {'change_oil': 1, 'inflate_tires': 0, 'diagnostic': 2},
        )


class HypercarViewTests(TestCase):
    def setUp(self):
        service_queue.reset()

    def test_welcome_and_menu_pages(self):
        response = self.client.get('/welcome/')
        self.assertContains(response, 'Welcome to the Hypercar Service!')

        response = self.client.get('/menu/')
        self.assertContains(response, 'Change oil')
        self.assertContains(response, 'Get diagnostic test')

    def test_ticket_shows_number_and_waiting_time(self):
        self.client.get('/get_ticket/change_oil')
        response = self.client.get('/get_ticket/diagnostic')
        self.assertContains(response, 'Your number is 2')
        self.assertContains(response, 'Please wait around 2 minutes')

    def test_operator_processing_flow(self):
        for service in ('diagnostic', 'change_oil'):
            self.client.get(f'/get_ticket/{service}')

        response = self.client.get('/processing', follow=True)
        self.assertContains(response, 'Change oil queue: 1')
        self.assertContains(response, 'Get diagnostic queue: 1')

        response = self.client.post('/processing')
        self.assertRedirects(response, '/next')

        response = self.client.get('/next')
        self.assertContains(response, 'Ticket #2')

        self.client.post('/processing')
        self.client.post('/processing')
        self.assertContains(self.client.get('/next'), 'Waiting for the next client')
