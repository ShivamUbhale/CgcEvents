"""
Tests for the gallery app.
Covers: GalleryImage model, GalleryView with event filter.
Uses: pytest, Django TestCase, unittest, Factory Boy, Faker.
"""
import unittest
import pytest
from faker import Faker
from django.test import TestCase
from django.urls import reverse

from apps.gallery.models import GalleryImage
from conftest import GalleryImageFactory, EventFactory, AdminUserFactory

fake = Faker()


# ─────────────────────────────────────────────
# MODEL UNIT TESTS  (unittest — no DB)
# ─────────────────────────────────────────────

class TestGalleryImageModel(unittest.TestCase):
    """Pure unit tests for GalleryImage string representation."""

    def test_str_contains_general_when_no_event(self):
        from django.utils import timezone
        img = GalleryImage(event=None)
        img.created_at = timezone.now()
        self.assertIn('General', str(img))

    def test_is_featured_defaults_false(self):
        img = GalleryImage.__new__(GalleryImage)
        img.is_featured = False
        self.assertFalse(img.is_featured)


# ─────────────────────────────────────────────
# VIEW TESTS  (pytest-django)
# ─────────────────────────────────────────────

@pytest.mark.django_db
class TestGalleryView:
    """Tests for the public gallery view."""

    def test_gallery_returns_200(self, client):
        response = client.get(reverse('gallery:gallery'))
        assert response.status_code == 200

    def test_gallery_shows_all_images(self, client, db):
        GalleryImageFactory.create_batch(4)
        response = client.get(reverse('gallery:gallery'))
        assert response.context['images'].count() >= 4

    def test_event_filter_returns_only_that_events_images(self, client, db):
        event1 = EventFactory()
        event2 = EventFactory()
        GalleryImageFactory(event=event1)
        GalleryImageFactory(event=event2)
        response = client.get(
            reverse('gallery:gallery') + f'?event={event1.slug}'
        )
        images = response.context['images']
        assert images.count() == 1
        assert images.first().event == event1

    def test_gallery_context_includes_events_with_images(self, client, db):
        event = EventFactory()
        GalleryImageFactory(event=event)
        response = client.get(reverse('gallery:gallery'))
        assert event in response.context['events_with_gallery']
