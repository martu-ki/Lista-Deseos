from django.db import migrations


def seed(apps, schema_editor):
    Plan = apps.get_model("subscriptions", "Plan")
    Subscription = apps.get_model("subscriptions", "Subscription")
    Account = apps.get_model("accounts", "Account")
    common = ["PROFILE", "PREFERENCES", "LINKS", "QR", "SEARCH", "TOTP", "RECOVERY", "SESSIONS"]
    free, _ = Plan.objects.get_or_create(code="FREE", defaults={
        "monthly_clp":0, "annual_clp":0, "list_limit":1,"wish_limit":20,
        "contact_limit":15,"image_limit":1,"features":common,
    })
    Plan.objects.get_or_create(code="PREMIUM",defaults={
        "monthly_clp":1990, "annual_clp":19900, "image_limit":5,
        "features":common+["EVENTS","CUSTOMIZATION","REMINDERS","HISTORY"],
    })
    for pk in Account.objects.filter(role="CLIENT").values_list("pk",flat=True).iterator():
        Subscription.objects.get_or_create(account_id=pk, defaults={"plan":free})


class Migration(migrations.Migration):
    dependencies=[("accounts","0004_initial_plan"),("subscriptions","0001_initial")]
    operations=[migrations.RunPython(seed,migrations.RunPython.noop)]
