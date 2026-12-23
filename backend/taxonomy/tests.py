from django.test import TestCase
from rest_framework.test import APIClient
from .models import Country


class CountryCatalogApiTests(TestCase):
    def test_country_catalog_returns_full_alphabetical_list_without_pagination(self):
        response = APIClient().get("/api/v1/countries/")
        self.assertEqual(response.status_code, 200)
        self.assertIsInstance(response.data, list)
        self.assertGreaterEqual(len(response.data), 195)
        names = [country["name"] for country in response.data]
        self.assertEqual(names, sorted(names, key=str.casefold))
        self.assertEqual(len({country["code"] for country in response.data}), len(response.data))
        self.assertTrue(all(country["id"] and len(country["code"]) == 2 for country in response.data))

    def test_country_catalog_has_unique_codes_and_ids(self):
        countries = list(Country.objects.all())
        self.assertGreaterEqual(len(countries), 195)
        self.assertEqual(len({country.code for country in countries}), len(countries))
        self.assertEqual(len({country.pk for country in countries}), len(countries))
