from django.contrib import admin
from .models import Comment, Category, SubCategory, Forum

# Register your models here.
admin.site.register(Forum)
admin.site.register(Comment)
admin.site.register(Category)
admin.site.register(SubCategory)

