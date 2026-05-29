from django.urls import path
from . import views

urlpatterns = [
    path("", views.home, name="home"),
    path("todos/", views.todos, name="Todos"),
    path("add/", views.add_todo, name="add_todo"),
    path("toggle/<int:id>/", views.toggle_todo, name="toggle_todo"),
    path("edit/<int:id>/", views.edit_todo, name="edit_todo"),
    path("delete/<int:id>/", views.delete_todo, name="delete_todo"),
]