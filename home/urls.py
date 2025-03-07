from django.urls import path
from . import views

urlpatterns = [
  path('', views.UserLoginView.as_view(), name='default'),
  path('login/', views.UserLoginView.as_view(), name='login'),
  path('logout/', views.user_logout_view, name='logout'),
  path('index/', views.index, name='index'),
  path('users/', views.users_view, name="users"),
  path('users/all/', views.UserAjaxDatatableView.as_view(), name="view-users"),
  path('ranks/', views.ranks_view, name="ranks"),
  path('ranks/all/', views.RankAjaxDatatableView.as_view(), name="view-ranks"),  
  path('ranks/create/', views.RankCreateView.as_view(), name="create-rank"),
  path('ranks/update/<int:pk>/', views.RankUpdateView.as_view(), name="update-rank"),
  path('ranks/delete/<int:pk>/', views.RankDeleteView.as_view(), name="delete-rank"),
]
