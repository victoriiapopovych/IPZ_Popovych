import requests


class ApiClient:
    BASE_URL = "http://127.0.0.1:8000/api"

    def __init__(self):
        self._access_token = None
        self._refresh_token = None
        self._current_user = None

    @property
    def access_token(self):
        return self._access_token

    @property
    def refresh_token(self):
        return self._refresh_token

    @property
    def current_user(self):
        return self._current_user

    @property
    def is_authenticated(self):
        return self._access_token is not None

    def _headers(self):
        headers = {
            "Content-Type": "application/json",
        }

        if self._access_token:
            headers["Authorization"] = (
                f"Bearer {self._access_token}"
            )

        return headers

    def login(self, email, password):
        try:
            response = requests.post(
                f"{self.BASE_URL}/token/",
                json={
                    "email": email,
                    "password": password,
                },
                timeout=10,
            )

            if response.status_code != 200:
                self._raise_api_error(response)

            data = response.json()

            self._access_token = data["access"]
            self._refresh_token = data["refresh"]
            self._current_user = data["user"]

            return self._current_user

        except requests.RequestException as error:
            raise ConnectionError(
                "Could not connect to StudentHub server."
            ) from error

    def logout(self):
        self._access_token = None
        self._refresh_token = None
        self._current_user = None

    def get_profile(self):
        return self.get(
            "/user/me/"
        )

    def update_profile(self, data):
        return self.patch(
            "/user/me/",
            data,
        )

    def get(self, endpoint, params=None):
        try:
            response = requests.get(
                f"{self.BASE_URL}{endpoint}",
                headers=self._headers(),
                params=params,
                timeout=10,
            )

            if not response.ok:
                self._raise_api_error(response)

            return response.json()

        except requests.RequestException as error:
            raise ConnectionError(
                "Could not connect to StudentHub server."
            ) from error

    def post(self, endpoint, data=None):
        try:
            response = requests.post(
                f"{self.BASE_URL}{endpoint}",
                headers=self._headers(),
                json=data,
                timeout=10,
            )

            if not response.ok:
                self._raise_api_error(response)

            if response.content:
                return response.json()

            return None

        except requests.RequestException as error:
            raise ConnectionError(
                "Could not connect to StudentHub server."
            ) from error

    def patch(self, endpoint, data=None):
        try:
            response = requests.patch(
                f"{self.BASE_URL}{endpoint}",
                headers=self._headers(),
                json=data,
                timeout=10,
            )

            if not response.ok:
                self._raise_api_error(response)

            if response.content:
                return response.json()

            return None

        except requests.RequestException as error:
            raise ConnectionError(
                "Could not connect to StudentHub server."
            ) from error

    def delete(self, endpoint):
        try:
            response = requests.delete(
                f"{self.BASE_URL}{endpoint}",
                headers=self._headers(),
                timeout=10,
            )

            if not response.ok:
                self._raise_api_error(response)

            if response.content:
                return response.json()

            return None

        except requests.RequestException as error:
            raise ConnectionError(
                "Could not connect to StudentHub server."
            ) from error

    @staticmethod
    def _raise_api_error(response):
        try:
            data = response.json()
        except ValueError:
            data = {}

        detail = data.get(
            "detail",
            "An unexpected server error occurred.",
        )

        if isinstance(detail, list):
            detail = " ".join(
                str(item)
                for item in detail
            )

        raise ValueError(str(detail))