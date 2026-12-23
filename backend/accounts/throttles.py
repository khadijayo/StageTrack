from rest_framework.throttling import AnonRateThrottle


class LoginRateThrottle(AnonRateThrottle):
    scope = "auth_login"


class AccountEmailRateThrottle(AnonRateThrottle):
    scope = "account_email"
