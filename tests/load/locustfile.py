import os
from locust import HttpUser, between, task

class Customer(HttpUser):
    wait_time = between(1, 3)

    @task
    def track(self):
        self.client.post("/tickets/async", headers={"X-API-Key": os.environ["API_KEY"]},
                         json={"ticket_id": "L1", "customer": "Asha",
                               "text": "Where is my order KRT-100002?"})