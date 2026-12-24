from django.db import migrations, models


class Migration(migrations.Migration):
    dependencies = [("accounts", "0003_policy_profile_relation_recipient_policy_relations_and_more")]
    operations = [
        migrations.SeparateDatabaseAndState(state_operations=[
            migrations.RenameField("account", "plan", "initial_plan"),
            migrations.AlterField("account", "initial_plan",
                models.CharField(max_length=10, default="FREE", db_column="plan", editable=False)),
        ])
    ]
