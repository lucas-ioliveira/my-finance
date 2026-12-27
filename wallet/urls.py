from django.urls import path
from wallet.views import (
    CategoryView, CategoryDeleteView, CategoryEditView,
    RevenueView, RevenueEditView, RevenueDeleteView, RevenueCloneView, RevenueReceiptView, RevenuePayView,
    ExpenseView, ExpenseDeleteView, ExpenseEditView, ExpenseCloneView, ExpenseReceiptView, ExpensePayView,
    InvestmentsView, InvestmentsEditView, InvestmentsDeleteView, InvestmentsCloneView, InvestmentsReceiptView, InvestmentsRealizeView
)


urlpatterns = [
    path('category/', CategoryView.as_view(), name='category'),
    path('category/edit/<int:category_id>/', CategoryEditView.as_view(), name='category-edit'),
    path('category/delete/<int:category_id>/', CategoryDeleteView.as_view(), name='category-delete'),

    path('revenue/', RevenueView.as_view(), name='revenue'),
    path('revenue/delete/<int:revenue_id>/', RevenueDeleteView.as_view(), name='revenue-delete'),
    path('revenue/edit/<int:revenue_id>/', RevenueEditView.as_view(), name='revenue-edit'),
    path('revenue/clone/<int:revenue_id>/', RevenueCloneView.as_view(), name='revenue-clone'),
    path('revenue/receipt/<int:revenue_id>/', RevenueReceiptView.as_view(), name='revenue_receipt'),
    path('revenue/pay/<int:revenue_id>/', RevenuePayView.as_view(), name='revenue-pay'),

    path('expense/', ExpenseView.as_view(), name='expense'),
    path('expense/delete/<int:expense_id>/', ExpenseDeleteView.as_view(), name='expense-delete'),
    path('expense/edit/<int:expense_id>/', ExpenseEditView.as_view(), name='expense-edit'),
    path('expense/clone/<int:expense_id>/', ExpenseCloneView.as_view(), name='expense-clone'),
    path("expense/receipt/<int:expense_id>/", ExpenseReceiptView.as_view(), name="expense_receipt"),
    path('expense/pay/<int:expense_id>/', ExpensePayView.as_view(), name='expense-pay'),

    path('investments/', InvestmentsView.as_view(), name='investments'),
    path('investments/delete/<int:investments_id>/', InvestmentsDeleteView.as_view(), name='investments-delete'),
    path('investments/edit/<int:investments_id>/', InvestmentsEditView.as_view(), name='investments-edit'),
    path('investments/clone/<int:investments_id>/', InvestmentsCloneView.as_view(), name='investments-clone'),
    path('investments/receipt/<int:investments_id>/', InvestmentsReceiptView.as_view(), name='investments_receipt'),
    path('investments/realize/<int:investments_id>/', InvestmentsRealizeView.as_view(), name='investments-realize'),
]
