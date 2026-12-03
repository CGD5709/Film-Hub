from locust import HttpUser, TaskSet, between, task
from splent_framework.environment.host import get_host_for_locust_testing

FAKENODO_API = "/fakenodo/api/deposit/depositions"


class FakenodoBehavior(TaskSet):
    """Load traffic exercising the Fakenodo Zenodo-compatible deposit API."""

    @task(5)
    def list_depositions(self):
        with self.client.get(FAKENODO_API, name=FAKENODO_API, catch_response=True) as response:
            if response.status_code != 200:
                response.failure(f"Unexpected status {response.status_code} on GET {FAKENODO_API}")
                return
            try:
                payload = response.json()
            except ValueError:
                response.failure("Fakenodo listing did not return JSON")
                return
            if not isinstance(payload, list):
                response.failure("Expected JSON list from Fakenodo listing")
                return
            response.success()

    @task(2)
    def deposition_lifecycle(self):
        dep_id = None
        payload = {"metadata": {"title": "Locust Fakenodo Load Test", "upload_type": "dataset"}}

        with self.client.post(FAKENODO_API, json=payload, name=f"{FAKENODO_API} [POST]", catch_response=True) as res:
            if res.status_code != 201:
                res.failure(f"Unexpected status {res.status_code} on POST {FAKENODO_API}")
                return
            try:
                dep_id = res.json().get("id")
            except ValueError:
                res.failure("Fakenodo create did not return JSON")
                return
            if not dep_id:
                res.failure("Missing deposition id on Fakenodo create response")
                return
            res.success()

        with self.client.get(
            f"{FAKENODO_API}/{dep_id}",
            name=f"{FAKENODO_API}/[id] [GET]",
            catch_response=True,
        ) as res:
            if res.status_code != 200:
                res.failure(f"Unexpected status {res.status_code} on GET deposition")
            else:
                res.success()

        with self.client.get(
            f"/fakenodo/records/{dep_id}",
            name="/fakenodo/records/[id] [GET]",
            catch_response=True,
        ) as res:
            if res.status_code != 200:
                res.failure(f"Unexpected status {res.status_code} on GET record")
            else:
                res.success()

        with self.client.delete(
            f"{FAKENODO_API}/{dep_id}",
            name=f"{FAKENODO_API}/[id] [DELETE]",
            catch_response=True,
        ) as res:
            if res.status_code != 204:
                res.failure(f"Unexpected status {res.status_code} on DELETE deposition")
            else:
                res.success()


class FakenodoUser(HttpUser):
    tasks = [FakenodoBehavior]
    wait_time = between(1, 3)
    host = get_host_for_locust_testing()
