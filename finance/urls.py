from django.urls import path
from . import views
from django.contrib.auth.decorators import login_required

urlpatterns = [
    # Tuition Source
    path('tuition-source/', login_required(views.tuition_source_view), name="tuition-source"),
    path('tuition-source/all/', login_required(views.TuitionSourceAjaxDatatableView.as_view()), name="view-tuition-source"),  
    path('tuition-source/create/', login_required(views.TuitionSourceCreateView.as_view()), name="create-tuition-source"),
    path('tuition-source/update/<int:pk>/', login_required(views.TuitionSourceUpdateView.as_view()), name="update-tuition-source"),
    path('tuition-source/delete/<int:pk>/', login_required(views.TuitionSourceDeleteView.as_view()), name="delete-tuition-source"),

    # Stipend Source
    path('stipend-source/', login_required(views.stipend_source_view), name="stipend-source"),
    path('stipend-source/all/', login_required(views.StipendSourceAjaxDatatableView.as_view()), name="view-stipend-source"),  
    path('stipend-source/create/', login_required(views.StipendSourceCreateView.as_view()), name="create-stipend-source"),
    path('stipend-source/update/<int:pk>/', login_required(views.StipendSourceUpdateView.as_view()), name="update-stipend-source"),
    path('stipend-source/delete/<int:pk>/', login_required(views.StipendSourceDeleteView.as_view()), name="delete-stipend-source"),

    # Cards
    path('cards/', login_required(views.cards_view), name="cards"),
    path('cards/all/', login_required(views.CardsAjaxDatatableView.as_view()), name="view-cards"),  
    path('cards/create/', login_required(views.CardsCreateView.as_view()), name="create-cards"),
    path('cards/update/<int:pk>/', login_required(views.CardsUpdateView.as_view()), name="update-cards"),
    path('cards/delete/<int:pk>/', login_required(views.CardsDeleteView.as_view()), name="delete-cards"),

    # Batch File
    path('batch-file/', login_required(views.batch_file_view), name="batch-file"),
    path('batch-file/all/', login_required(views.BatchFileAjaxDatatableView.as_view()), name="view-batch-file"),  
    path('batch-file/create/', login_required(views.BatchFileCreateView.as_view()), name="create-batch-file"),
    path('batch-file/update/<int:pk>/', login_required(views.BatchFileUpdateView.as_view()), name="update-batch-file"),
    path('batch-file/delete/<int:pk>/', login_required(views.BatchFileDeleteView.as_view()), name="delete-batch-file"),

    # Mode
    path('mode/', login_required(views.mode_view), name="mode"),
    path('mode/all/', login_required(views.ModeAjaxDatatableView.as_view()), name="view-mode"),  
    path('mode/create/', login_required(views.ModeCreateView.as_view()), name="create-mode"),
    path('mode/update/<int:pk>/', login_required(views.ModeUpdateView.as_view()), name="update-mode"),
    path('mode/delete/<int:pk>/', login_required(views.ModeDeleteView.as_view()), name="delete-mode"),

    # Payment Status
    path('payment-status/', login_required(views.payment_status_view), name="payment-status"),
    path('payment-status/all/', login_required(views.PaymentStatusAjaxDatatableView.as_view()), name="view-payment-status"),  
    path('payment-status/create/', login_required(views.PaymentStatusCreateView.as_view()), name="create-payment-status"),
    path('payment-status/update/<int:pk>/', login_required(views.PaymentStatusUpdateView.as_view()), name="update-payment-status"),
    path('payment-status/delete/<int:pk>/', login_required(views.PaymentStatusDeleteView.as_view()), name="delete-payment-status"),

    # EBSO Account
    path('EBSOAcct/', login_required(views.EBSOAcct_view), name="EBSOAcct"),
    path('EBSOAcct/all/', login_required(views.EBSOAcctAjaxDatatableView.as_view()), name="view-EBSOAcct"),  
    path('EBSOAcct/create/', login_required(views.EBSOAcctCreateView.as_view()), name="create-EBSOAcct"),
    path('EBSOAcct/update/<int:pk>/', login_required(views.EBSOAcctUpdateView.as_view()), name="update-EBSOAcct"),
    path('EBSOAcct/delete/<int:pk>/', login_required(views.EBSOAcctDeleteView.as_view()), name="delete-EBSOAcct"),
]