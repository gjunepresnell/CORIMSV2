from django.urls import path
from . import views

urlpatterns = [
    path('tuition-source/', views.tuition_source_view, name="tuition-source"),
    path('tuition-source/all/', views.TuitionSourceAjaxDatatableView.as_view(), name="view-tuition-source"),  
    path('tuition-source/create/', views.TuitionSourceCreateView.as_view(), name="create-tuition-source"),
    path('tuition-source/update/<int:pk>/', views.TuitionSourceUpdateView.as_view(), name="update-tuition-source"),
    path('tuition-source/delete/<int:pk>/', views.TuitionSourceDeleteView.as_view(), name="delete-tuition-source"),

    path('stipend-source/', views.stipend_source_view, name="stipend-source"),
    path('stipend-source/all/', views.StipendSourceAjaxDatatableView.as_view(), name="view-stipend-source"),  
    path('stipend-source/create/', views.StipendSourceCreateView.as_view(), name="create-stipend-source"),
    path('stipend-source/update/<int:pk>/', views.StipendSourceUpdateView.as_view(), name="update-stipend-source"),
    path('stipend-source/delete/<int:pk>/', views.StipendSourceDeleteView.as_view(), name="delete-stipend-source"),

    path('cards/', views.cards_view, name="cards"),
    path('cards/all/', views.CardsAjaxDatatableView.as_view(), name="view-cards"),  
    path('cards/create/', views.CardsCreateView.as_view(), name="create-cards"),
    path('cards/update/<int:pk>/', views.CardsUpdateView.as_view(), name="update-cards"),
    path('cards/delete/<int:pk>/', views.CardsDeleteView.as_view(), name="delete-cards"),

    path('batch-file/', views.batch_file_view, name="batch-file"),
    path('batch-file/all/', views.BatchFileAjaxDatatableView.as_view(), name="view-batch-file"),  
    path('batch-file/create/', views.BatchFileCreateView.as_view(), name="create-batch-file"),
    path('batch-file/update/<int:pk>/', views.BatchFileUpdateView.as_view(), name="update-batch-file"),
    path('batch-file/delete/<int:pk>/', views.BatchFileDeleteView.as_view(), name="delete-batch-file"),
]