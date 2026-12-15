
from django.db import migrations


def migrate_individual_quotes(apps, schema_editor):
    QuoteLog = apps.get_model('Backend', 'QuoteLog')
    IndividualQuote = apps.get_model('Backend', 'IndividualQuote')

    db_alias = schema_editor.connection.alias

    quotes = QuoteLog.objects.using(db_alias).all().iterator()

    for quote in quotes:
        IndividualQuote.objects.using(db_alias).create(
            quote_id=quote.pk,
            municipality_id=quote.municipality_id,
            product_id=quote.product_id,
            subsegment_id=quote.subsegment_id,
            capacity=quote.capacity,
            suggested_price_id=quote.suggested_price_id,
            floor_price_id=quote.floor_price_id,
        )


class Migration(migrations.Migration):

    dependencies = [
        ('Backend', '0066_remove_quotelog_capacity_remove_quotelog_floor_price_and_more'),
    ]

    operations = [
        migrations.RunPython(
            migrate_individual_quotes,
            reverse_code=migrations.RunPython.noop,
        ),
    ]
