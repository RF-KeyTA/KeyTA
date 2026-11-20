from django import forms
from django.contrib import admin
from django_select2.forms import Select2Widget

from keyta.admin.base_admin import BaseAdmin

from ..json_value import JSONValue
from ..models import KeywordCallParameter


class KeywordCallParameterForm(forms.ModelForm):
    def clean(self):
        cleaned_data = super().clean()

        if 'value_ref' in cleaned_data and cleaned_data['value_ref'] is None:
            json_value = JSONValue.from_json(self.instance.value)
            json_value.pk = None
            self.instance.value = json_value.jsonify()

        return cleaned_data


# This admin is necessary in order to delete args in the varargs inline
@admin.register(KeywordCallParameter)
class KeywordCallParameterAdmin(BaseAdmin):
    fields = ['keyword_call', 'parameter', 'value', 'value_ref', 'user']
    readonly_fields = ['keyword_call', 'parameter', 'value', 'user']
    form = KeywordCallParameterForm

    def formfield_for_dbfield(self, db_field, request, **kwargs):
        field = super().formfield_for_dbfield(db_field, request, **kwargs)
        kw_call_param_pk = request.resolver_match.kwargs['object_id']
        kw_call_param = KeywordCallParameter.objects.get(pk=kw_call_param_pk)
        value_ref_pk = JSONValue.from_json(kw_call_param.value).pk

        if db_field.name == 'value_ref':
            field.queryset = field.queryset.filter(pk=value_ref_pk)
            field.widget = Select2Widget()

        return field
