from django.test import TestCase
from .models import Product

class CatalogTests(TestCase):
    def test_only_published_products_are_listed(self):
        Product.objects.create(slug="demo",title="Demo",kind="Jeu",category="Aventure",price=0,description="Demo",published=True)
        Product.objects.create(slug="draft",title="Draft",kind="Asset",category="3D",price=10,description="Draft",published=False)
        response = self.client.get("/api/catalog/")
        self.assertEqual(response.status_code,200)
        self.assertEqual([p["id"] for p in response.json()],["demo"])
    def test_catalog_is_read_only(self):
        self.assertEqual(self.client.post("/api/catalog/").status_code,405)

class DeploymentSettingsTests(TestCase):
    def test_vercel_deployment_hosts_are_allowed(self):
        from config.settings import allowed_hosts_from_environment

        hosts = allowed_hosts_from_environment({
            "DJANGO_ALLOWED_HOSTS": "localhost,127.0.0.1",
            "VERCEL_URL": "melen-backend-preview.vercel.app",
            "VERCEL_BRANCH_URL": "https://melen-backend-git-main.vercel.app/",
            "VERCEL_PROJECT_PRODUCTION_URL": "melen-backend.vercel.app",
        })

        self.assertEqual(hosts, [
            "localhost",
            "127.0.0.1",
            "melen-backend-preview.vercel.app",
            "melen-backend-git-main.vercel.app",
            "melen-backend.vercel.app",
        ])

    def test_debug_is_disabled_on_vercel_even_if_explicitly_enabled(self):
        from config.settings import debug_enabled_from_environment

        self.assertFalse(debug_enabled_from_environment({"VERCEL": "1"}))
        self.assertFalse(debug_enabled_from_environment({"VERCEL": "1", "DJANGO_DEBUG": "1"}))
        self.assertTrue(debug_enabled_from_environment({}))
        self.assertFalse(debug_enabled_from_environment({"DJANGO_DEBUG": "0"}))

    def test_production_root_does_not_redirect_to_localhost_without_storefront_url(self):
        import os
        from unittest.mock import patch
        from django.test import override_settings

        with patch.dict(os.environ, {"STOREFRONT_URL": ""}), override_settings(
            DEBUG=False,
            ALLOWED_HOSTS=["melen-backend.vercel.app"],
        ):
            response = self.client.get("/", HTTP_HOST="melen-backend.vercel.app")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"service": "Melen Studio API", "status": "ok"})

class DashboardTests(TestCase):
    def test_dashboard_shows_library_and_comment_activity(self):
        from django.contrib.auth import get_user_model
        from .models import Entitlement, GameComment
        user = get_user_model().objects.create_superuser(username="dashboard-admin", password="test-only")
        product = Product.objects.create(slug="dashboard-game", title="Dashboard Game", kind="Jeu", category="Aventure", description="Test", published=True)
        Entitlement.objects.create(user=user, product=product)
        GameComment.objects.create(user=user, product=product, body="Très bon jeu")
        self.client.force_login(user)
        response = self.client.get("/admin/")
        self.assertContains(response, "Produits attribués")
        self.assertContains(response, "Commentaires récents")
        self.assertContains(response, "Très bon jeu")

    def test_admin_dashboard_renders(self):
        from django.contrib.auth import get_user_model
        user = get_user_model().objects.create_superuser(username="test-admin",email="test@example.com",password="test-only")
        self.client.force_login(user)
        response = self.client.get("/admin/")
        self.assertEqual(response.status_code,200)
        self.assertContains(response,"Tableau de bord")
        self.assertContains(response,"Ajouter un produit")
    def test_product_list_renders(self):
        from django.contrib.auth import get_user_model
        user = get_user_model().objects.create_superuser(username="test-admin",email="test@example.com",password="test-only")
        self.client.force_login(user)
        self.assertEqual(self.client.get("/admin/store/product/").status_code,200)

class ReleaseTests(TestCase):
    def test_release_file_is_saved_with_product_version(self):
        from django.core.files.uploadedfile import SimpleUploadedFile
        from django.test import override_settings
        from tempfile import TemporaryDirectory
        from pathlib import Path
        from unittest.mock import patch
        from django.core.files.storage import FileSystemStorage
        from .models import ProductRelease
        with TemporaryDirectory(dir=Path(__file__).resolve().parents[2]) as folder, patch.object(ProductRelease._meta.get_field("file"), "storage", FileSystemStorage(location=folder)):
            product = Product.objects.create(slug="test-game",title="Test",kind="Jeu",category="Aventure",description="Demo")
            release = ProductRelease.objects.create(product=product,version="1.0",channel="demo",platform="windows",
                file=SimpleUploadedFile("demo.zip",b"example archive"))
            self.assertTrue(release.file.name.startswith("releases/test-game/demo/windows/1-0/"))
            with release.file.open("rb") as uploaded:
                self.assertEqual(uploaded.read(),b"example archive")
    def test_release_admin_form(self):
        from django.contrib.auth import get_user_model
        user = get_user_model().objects.create_superuser(username="release-admin",password="test-only")
        self.client.force_login(user)
        self.assertEqual(self.client.get("/admin/store/productrelease/add/").status_code,200)

class ReleaseCatalogTests(TestCase):
    def test_only_published_releases_are_listed(self):
        from .models import ProductRelease
        product = Product.objects.create(slug="release-game",title="Test",kind="Jeu",category="Aventure",description="Demo",published=True)
        ProductRelease.objects.create(product=product,version="1.0",file="example.zip",published=True)
        ProductRelease.objects.create(product=product,version="2.0",file="draft.zip",published=False)
        releases = self.client.get("/api/catalog/").json()[0]["releases"]
        self.assertEqual([r["version"] for r in releases],["1.0"])

class AuthTests(TestCase):
    password = "CorrectHorse1"

    def post(self, path, payload, token=""):
        headers = {"HTTP_AUTHORIZATION": f"Bearer {token}"} if token else {}
        return self.client.post(path, data=payload, content_type="application/json", **headers)

    def register(self, email="joueur@exemple.fr", name="Awa"):
        return self.post("/api/auth/register/", {"email": email, "password": self.password, "name": name})

    def test_register_login_and_me(self):
        created = self.register()
        self.assertEqual(created.status_code, 201)
        access = created.json()["access"]
        me = self.client.get("/api/auth/me/", HTTP_AUTHORIZATION=f"Bearer {access}")
        self.assertEqual(me.json()["user"]["name"], "Awa")
        self.assertFalse(me.json()["user"]["totp_enabled"])
        again = self.post("/api/auth/login/", {"email": "joueur@exemple.fr", "password": self.password})
        self.assertIn("access", again.json())
        self.assertEqual(self.post("/api/auth/login/", {"email": "joueur@exemple.fr", "password": "mauvais-mot"}).status_code, 401)
        self.assertEqual(self.register().status_code, 409)

    def test_refresh_rotates_and_logout_revokes(self):
        created = self.register().json()
        refreshed = self.post("/api/auth/refresh/", {"refresh": created["refresh"]})
        self.assertEqual(refreshed.status_code, 200)
        self.assertEqual(self.post("/api/auth/refresh/", {"refresh": created["refresh"]}).status_code, 401)
        self.assertEqual(self.post("/api/auth/refresh/", {"refresh": created["access"]}).status_code, 401)
        current = refreshed.json()["refresh"]
        self.assertEqual(self.post("/api/auth/logout/", {"refresh": current}).status_code, 200)
        self.assertEqual(self.post("/api/auth/refresh/", {"refresh": current}).status_code, 401)
        self.assertEqual(self.client.get("/api/auth/me/").status_code, 401)

    def test_totp_is_required_after_confirmation(self):
        import pyotp
        access = self.register().json()["access"]
        setup = self.post("/api/auth/2fa/setup/", {}, access)
        self.assertEqual(setup.status_code, 200)
        secret = setup.json()["secret"]
        code = pyotp.TOTP(secret).now()
        confirmed = self.post("/api/auth/2fa/confirm/", {"code": code}, access)
        self.assertEqual(confirmed.status_code, 200)
        self.assertTrue(confirmed.json()["user"]["totp_enabled"])
        recovery = confirmed.json()["recovery_codes"]
        self.assertEqual(len(recovery), 8)
        login = self.post("/api/auth/login/", {"email": "joueur@exemple.fr", "password": self.password})
        self.assertTrue(login.json()["mfa_required"])
        challenge = login.json()["challenge"]
        self.assertEqual(self.post("/api/auth/verify/", {"challenge": challenge, "code": "000000"}).status_code, 401)
        verified = self.post("/api/auth/verify/", {"challenge": challenge, "code": pyotp.TOTP(secret).now()})
        self.assertEqual(verified.status_code, 200)
        self.assertIn("access", verified.json())
        self.assertEqual(self.post("/api/auth/verify/", {"challenge": challenge, "code": pyotp.TOTP(secret).now()}).status_code, 401)
        second = self.post("/api/auth/login/", {"email": "joueur@exemple.fr", "password": self.password}).json()["challenge"]
        with_recovery = self.post("/api/auth/verify/", {"challenge": second, "code": recovery[0]})
        self.assertEqual(with_recovery.status_code, 200)
        reused = self.post("/api/auth/login/", {"email": "joueur@exemple.fr", "password": self.password}).json()["challenge"]
        self.assertEqual(self.post("/api/auth/verify/", {"challenge": reused, "code": recovery[0]}).status_code, 401)
        fresh = with_recovery.json()["access"]
        disabled = self.post("/api/auth/2fa/disable/", {"password": self.password, "code": pyotp.TOTP(secret).now()}, fresh)
        self.assertEqual(disabled.status_code, 200)
        self.assertFalse(disabled.json()["user"]["totp_enabled"])
        self.assertIn("access", self.post("/api/auth/login/", {"email": "joueur@exemple.fr", "password": self.password}).json())

class CommunityTests(TestCase):
    def setUp(self):
        from django.contrib.auth import get_user_model
        self.user = get_user_model().objects.create_user(username="player",email="player@example.com")
        self.game = Product.objects.create(slug="community-game",title="Game",kind="Jeu",category="Aventure",description="Demo",published=True)

    def test_profile_name_and_avatar(self):
        from unittest.mock import patch
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from io import BytesIO
        from PIL import Image
        from django.core.files.storage import FileSystemStorage
        from django.core.files.uploadedfile import SimpleUploadedFile
        from .models import PlayerProfile
        image = BytesIO()
        Image.new("RGB",(40,40),"orange").save(image,format="PNG")
        with TemporaryDirectory(dir=Path(__file__).resolve().parents[2]) as folder, \
             patch("store.community_views._require_user",return_value=(self.user,None)), \
             patch.object(PlayerProfile._meta.get_field("avatar"),"storage",FileSystemStorage(location=folder,base_url="/media/")):
            response = self.client.post("/api/community/profile/update/",{
                "display_name":"Joueur test","avatar":SimpleUploadedFile("photo.png",image.getvalue(),content_type="image/png")})
            self.assertEqual(response.status_code,200)
            self.assertEqual(response.json()["name"],"Joueur test")
            self.assertTrue(response.json()["avatar"].endswith(".webp"))

    def test_comment_lifecycle(self):
        from unittest.mock import patch
        with patch("store.community_views._require_user",return_value=(self.user,None)):
            url = "/api/community/games/community-game/comments/"
            response = self.client.post("/api/community/games/comments/submit/?slug=community-game",data='{"body":"Très bon jeu"}',content_type="application/json")
            self.assertEqual(response.status_code,200)
            self.assertEqual(self.client.get(url).json()["comments"][0]["body"],"Très bon jeu")
            response = self.client.post("/api/community/games/comments/submit/?slug=community-game",data='{"body":"Très bon jeu !"}',content_type="application/json")
            self.assertEqual(response.status_code,200)
            response = self.client.post("/api/community/games/comments/submit/?slug=community-game",data='{"action":"delete"}',content_type="application/json")
            self.assertEqual(response.status_code,200)
            self.assertEqual(self.client.get(url).json()["comments"],[])

class CoverAndR2Tests(TestCase):
    def test_r2_connection_check_uses_configured_bucket(self):
        from io import StringIO
        from unittest.mock import Mock, patch
        from django.core.management import call_command
        from django.test import override_settings

        storage = Mock()
        with override_settings(R2_BUCKET_NAME="test-bucket"), patch(
            "store.management.commands.check_r2.storages"
        ) as configured_storages:
            configured_storages.__getitem__.return_value = storage
            output = StringIO()
            call_command("check_r2", stdout=output)

        storage.bucket.meta.client.head_bucket.assert_called_once_with(Bucket="test-bucket")
        self.assertIn("Connexion R2 réussie", output.getvalue())

    def test_r2_connection_check_reports_unconfigured_storage(self):
        from django.core.management import call_command, CommandError
        from django.test import override_settings

        with override_settings(R2_BUCKET_NAME=""):
            with self.assertRaisesMessage(CommandError, "R2 n’est pas configuré"):
                call_command("check_r2")

    def test_r2_connection_check_reports_access_errors(self):
        from unittest.mock import Mock, patch
        from botocore.exceptions import ClientError
        from django.core.management import call_command, CommandError
        from django.test import override_settings

        storage = Mock()
        storage.bucket.meta.client.head_bucket.side_effect = ClientError(
            {"Error": {"Code": "AccessDenied", "Message": "Access denied"}},
            "HeadBucket",
        )
        with override_settings(R2_BUCKET_NAME="test-bucket"), patch(
            "store.management.commands.check_r2.storages"
        ) as configured_storages:
            configured_storages.__getitem__.return_value = storage
            with self.assertRaisesMessage(CommandError, "AccessDenied"):
                call_command("check_r2")

    def test_cover_reference_can_be_associated(self):
        from unittest.mock import Mock, patch
        from django.test import override_settings
        from .forms import ProductForm
        bucket = Mock()
        bucket.exists.return_value = True
        with override_settings(R2_BUCKET_NAME="test-bucket"), patch("store.forms.storages", {"releases":bucket}):
            form = ProductForm(data={"slug":"cover-game","title":"Cover game","kind":"Jeu","category":"FPS",
                "price":"0","art":"moss","description":"Test","rating":"—","published":"on",
                "cover_r2_key":"covers/game.jpg"})
            self.assertTrue(form.is_valid(),form.errors)
            product = form.save()
            self.assertEqual(product.cover.name,"covers/game.jpg")
            bucket.exists.assert_called_with("covers/game.jpg")

    def test_existing_release_reference_and_demo(self):
        from unittest.mock import Mock, patch
        from django.test import override_settings
        from .forms import ProductReleaseForm
        product = Product.objects.create(slug="linked-game",title="Linked",kind="Jeu",category="FPS",description="Test",published=True)
        bucket = Mock()
        bucket.exists.return_value = True
        with override_settings(R2_BUCKET_NAME="test-bucket"), patch("store.forms.storages", {"releases":bucket}):
            form = ProductReleaseForm(data={"product":product.pk,"version":"1.0","channel":"demo",
                "platform":"windows","r2_key":"domple/demo.zip","published":"on"})
            self.assertTrue(form.is_valid(),form.errors)
            release = form.save()
            self.assertEqual(release.file.name,"domple/demo.zip")
        with override_settings(R2_BUCKET_NAME="test-bucket"), patch("django.core.files.storage.Storage.url",return_value="https://example.com/demo.zip"):
            self.assertTrue(release.published)

    def test_published_demo_downloads_from_local_storage(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        from django.core.files.base import ContentFile
        from django.core.files.storage import FileSystemStorage
        from django.test import override_settings
        from .models import ProductRelease
        with TemporaryDirectory(dir=Path(__file__).resolve().parents[2]) as folder, \
             override_settings(R2_BUCKET_NAME=""), \
             patch.object(ProductRelease._meta.get_field("file"), "storage", FileSystemStorage(location=folder)):
            product = Product.objects.create(slug="download-game",title="Game",kind="Jeu",category="FPS",description="Test",published=True)
            ProductRelease.objects.create(product=product,version="1.0",channel="demo",file=ContentFile(b"demo",name="demo.zip"),published=True)
            response = self.client.get("/api/games/download-game/demo/")
            self.assertEqual(response.status_code,200)
            self.assertEqual(b"".join(response.streaming_content),b"demo")
            response.close()

class FreeGameDownloadTests(TestCase):
    def test_free_game_download_and_paid_game_unavailable(self):
        from pathlib import Path
        from tempfile import TemporaryDirectory
        from unittest.mock import patch
        from django.core.files.base import ContentFile
        from django.core.files.storage import FileSystemStorage
        from django.test import override_settings
        from .models import ProductRelease
        with TemporaryDirectory(dir=Path(__file__).resolve().parents[2]) as folder, \
             override_settings(R2_BUCKET_NAME=""), \
             patch.object(ProductRelease._meta.get_field("file"), "storage", FileSystemStorage(location=folder)):
            game = Product.objects.create(slug="free-game",title="Free",kind="Jeu",category="FPS",description="Test",price=0,published=True)
            ProductRelease.objects.create(product=game,version="1.0",channel="full",file=ContentFile(b"game",name="game.zip"),published=True)
            response = self.client.get("/api/games/free-game/download/")
            self.assertEqual(response.status_code,200)
            self.assertEqual(b"".join(response.streaming_content),b"game")
            response.close()
            game.price = 10
            game.save()
            self.assertEqual(self.client.get("/api/games/free-game/download/").status_code,404)

class LibraryTests(TestCase):
    def setUp(self):
        from django.contrib.auth import get_user_model
        self.user = get_user_model().objects.create_user(username="library-player")
        self.free = Product.objects.create(slug="free-library",title="Free",kind="Jeu",category="FPS",description="Test",price=0,published=True)
        self.paid = Product.objects.create(slug="paid-library",title="Paid",kind="Jeu",category="FPS",description="Test",price=20,published=True)

    def test_free_acquisition_persists_and_is_idempotent(self):
        from unittest.mock import patch
        from .models import Entitlement
        with patch("store.library_views._require_user",return_value=(self.user,None)):
            for _ in range(2):
                response = self.client.post("/api/library/add/",data='{"product":"free-library"}',content_type="application/json")
                self.assertEqual(response.status_code,200)
            self.assertEqual(Entitlement.objects.filter(user=self.user,product=self.free).count(),1)
            self.assertEqual(self.client.get("/api/library/").json()["product_ids"],["free-library"])

    def test_paid_product_is_not_acquired_as_free(self):
        from unittest.mock import patch
        from .models import Entitlement
        with patch("store.library_views._require_user",return_value=(self.user,None)):
            response = self.client.post("/api/library/add/",data='{"product":"paid-library"}',content_type="application/json")
            self.assertEqual(response.status_code,404)
            self.assertFalse(Entitlement.objects.filter(user=self.user,product=self.paid).exists())

    def test_admin_assigned_product_appears_in_library(self):
        from unittest.mock import patch
        from .models import Entitlement
        Entitlement.objects.create(user=self.user,product=self.paid)
        with patch("store.library_views._require_user",return_value=(self.user,None)):
            self.assertEqual(self.client.get("/api/library/").json()["product_ids"],["paid-library"])

class OrderWorkflowTests(TestCase):
    def setUp(self):
        from django.contrib.auth import get_user_model
        self.user = get_user_model().objects.create_user(username="order-player")
        self.product = Product.objects.create(slug="paid-order-game",title="Game",kind="Jeu",category="FPS",description="Test",price=13113,published=True)

    def test_order_uses_catalog_price_and_stays_pending(self):
        from unittest.mock import patch
        from .models import Order, Entitlement
        with patch("store.order_views._require_user",return_value=(self.user,None)):
            response = self.client.post("/api/orders/create/",data='{"products":["paid-order-game"],"total":"0.01"}',content_type="application/json")
            self.assertEqual(response.status_code,201)
            order = Order.objects.get()
            self.assertEqual(str(order.total),"13113.00")
            self.assertEqual(order.status,"pending")
            self.assertFalse(Entitlement.objects.filter(user=self.user).exists())
            self.assertEqual(self.client.get("/api/orders/").json()["orders"][0]["id"],order.pk)

    def test_admin_confirmation_grants_possession(self):
        from unittest.mock import patch
        from django.contrib import admin
        from .admin import OrderAdmin
        from .models import Order, OrderItem, Entitlement
        order = Order.objects.create(user=self.user,total="13113")
        OrderItem.objects.create(order=order,product=self.product,price="13113")
        model_admin = OrderAdmin(Order,admin.site)
        with patch.object(model_admin,"message_user"):
            model_admin.confirm_external_payment(None,Order.objects.filter(pk=order.pk))
        order.refresh_from_db()
        self.assertEqual(order.status,"paid")
        self.assertTrue(Entitlement.objects.filter(user=self.user,product=self.product).exists())

    def test_download_requires_possession_and_published_release(self):
        from unittest.mock import patch, PropertyMock
        from django.test import override_settings
        from .models import Entitlement, ProductRelease
        ProductRelease.objects.create(product=self.product,version="1.0",file="games/game.zip",published=True)
        with patch("store.order_views._require_user",return_value=(self.user,None)):
            self.assertEqual(self.client.get("/api/library/download/paid-order-game/").status_code,404)
            Entitlement.objects.create(user=self.user,product=self.product)
            with override_settings(R2_BUCKET_NAME="test"), patch("django.db.models.fields.files.FieldFile.url",new_callable=PropertyMock,return_value="https://example.com/game.zip"):
                response = self.client.get("/api/library/download/paid-order-game/")
                self.assertEqual(response.json()["url"],"https://example.com/game.zip")
