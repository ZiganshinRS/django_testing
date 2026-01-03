import pytest
from rest_framework.test import APIClient
from django.urls import reverse
from model_bakery import baker

from students.models import Course, Student


@pytest.fixture
def api_client():
    return APIClient()


@pytest.fixture
def student_factory():
    def factory(**kwargs):
        return baker.make(Student, **kwargs)
    return factory


@pytest.fixture
def course_factory():
    def factory(**kwargs):
        return baker.make(Course, **kwargs)
    return factory


@pytest.mark.django_db
def test_retrieve_course(api_client, course_factory):
    course = course_factory()

    url = reverse("courses-detail", args=[course.id])
    response = api_client.get(url)

    assert response.status_code == 200
    assert response.data["id"] == course.id
    assert response.data["name"] == course.name


@pytest.mark.django_db
def test_list_courses(api_client, course_factory):
    courses = course_factory(_quantity=3)

    url = reverse("courses-list")
    response = api_client.get(url)

    assert response.status_code == 200
    assert len(response.data) == len(courses)


@pytest.mark.django_db
def test_filter_courses_by_id(api_client, course_factory):
    course1 = course_factory()
    course2 = course_factory()

    url = reverse("courses-list")
    response = api_client.get(url, data={"id": [course1.id]})

    assert response.status_code == 200
    assert len(response.data) == 1
    assert response.data[0]["id"] == course1.id


@pytest.mark.django_db
def test_filter_courses_by_name(api_client, course_factory):
    course1 = course_factory(name="Python")
    course2 = course_factory(name="Django")

    url = reverse("courses-list")
    response = api_client.get(url, data={"name": "Python"})

    assert response.status_code == 200
    assert len(response.data) == 1
    assert response.data[0]["name"] == "Python"


@pytest.mark.django_db
def test_create_course(api_client):
    url = reverse("courses-list")
    data = {
        "name": "Новый курс",
        "students": []
    }

    response = api_client.post(url, data=data, format="json")

    assert response.status_code == 201
    assert Course.objects.count() == 1
    assert Course.objects.first().name == "Новый курс"


@pytest.mark.django_db
def test_update_course(api_client, course_factory):
    course = course_factory(name="Старое название")

    url = reverse("courses-detail", args=[course.id])
    data = {
        "name": "Обновленное название",
        "students": []
    }

    response = api_client.put(url, data=data, format="json")

    assert response.status_code == 200
    course.refresh_from_db()
    assert course.name == "Обновленное название"


@pytest.mark.django_db
def test_delete_course(api_client, course_factory):
    course = course_factory()

    url = reverse("courses-detail", args=[course.id])
    response = api_client.delete(url)

    assert response.status_code == 204
    assert Course.objects.count() == 0
