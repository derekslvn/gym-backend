from django.urls import path
from .views import RegisterView, LoginView, MemberProfileView, WeightHistoryView, AdminAnalyticsView, MemberTodayView, health_check


urlpatterns = [
    path("register/", RegisterView.as_view(), name="register"),
    path("login/", LoginView.as_view(), name="login"),
    path("profile/", MemberProfileView.as_view(), name="profile"),

    # weight history
    path("weights/", WeightHistoryView.as_view(), name="weights"),
    path("weights/<int:entry_id>/", WeightHistoryView.as_view(), name="weights-delete"),

    # trainer/admin
    path("admin/analytics/", AdminAnalyticsView.as_view(), name="admin-analytics"),
    path("member/today/", MemberTodayView.as_view()),
    path("health/", health_check),
    

]
