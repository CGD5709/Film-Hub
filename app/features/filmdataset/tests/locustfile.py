import random
import re

from locust import HttpUser, TaskSet, between, task
from splent_framework.environment.host import get_host_for_locust_testing

DOI_PATH_RE = re.compile(r'href="[^"]*(/doi/[^"]+)"')
DOWNLOAD_ID_RE = re.compile(r"/filmdataset/download/(\d+)")


class FilmdatasetBehavior(TaskSet):
    """Read-only load traffic over the Film-Hub filmdataset endpoints."""

    def on_start(self):
        self.film_doi_paths = []
        self.film_dataset_ids = []
        self._discover_film_datasets()

    def _discover_film_datasets(self):
        with self.client.get("/filmdataset", name="/filmdataset", catch_response=True) as response:
            if response.status_code != 200:
                response.failure(f"Unexpected status {response.status_code} on /filmdataset")
                return
            if "Film-Hub" not in response.text:
                response.failure("Missing Film-Hub heading on /filmdataset")
                return

            doi_paths = [path if path.endswith("/") else f"{path}/" for path in DOI_PATH_RE.findall(response.text)]
            dataset_ids = DOWNLOAD_ID_RE.findall(response.text)
            if doi_paths:
                self.film_doi_paths = list(dict.fromkeys(doi_paths))
            if dataset_ids:
                self.film_dataset_ids = list(dict.fromkeys(dataset_ids))
            response.success()

    @task(5)
    def index(self):
        self._discover_film_datasets()

    @task(3)
    def view_film_dataset_detail(self):
        if not self.film_doi_paths:
            self._discover_film_datasets()
            if not self.film_doi_paths:
                return

        doi_path = random.choice(self.film_doi_paths)
        with self.client.get(doi_path, name="/doi/[film-doi]/", catch_response=True) as response:
            if response.status_code != 200:
                response.failure(f"Unexpected status {response.status_code} on {doi_path}")
            else:
                response.success()

    @task(3)
    def preview_film_dataset(self):
        if not self.film_dataset_ids:
            self._discover_film_datasets()
            if not self.film_dataset_ids:
                return

        dataset_id = random.choice(self.film_dataset_ids)
        url = f"/filmdataset/{dataset_id}/preview?page=1&per_page=10"
        with self.client.get(url, name="/filmdataset/[id]/preview", catch_response=True) as response:
            if response.status_code != 200:
                response.failure(f"Unexpected status {response.status_code} on {url}")
                return
            try:
                payload = response.json()
            except ValueError:
                response.failure("Invalid preview JSON payload")
                return
            if not isinstance(payload, dict) or "headers" not in payload or "rows" not in payload:
                response.failure("Invalid preview JSON payload")
                return
            response.success()


class FilmdatasetUser(HttpUser):
    tasks = [FilmdatasetBehavior]
    wait_time = between(1, 3)
    host = get_host_for_locust_testing()
