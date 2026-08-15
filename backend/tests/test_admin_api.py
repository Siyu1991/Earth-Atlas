import unittest

from fastapi import HTTPException

from app.api.admin import RESOURCE_PIC_ROOT, _local_image_path
from app.main import app


class AdminApiTests(unittest.TestCase):
    def test_admin_router_is_registered(self) -> None:
        paths = {route.path for route in app.routes}
        self.assertIn("/api/v1/admin/dashboard", paths)
        self.assertIn("/api/v1/admin/species/{species_id}/images", paths)
        self.assertIn(
            "/api/v1/admin/species/{species_id}/images/{image_index}", paths
        )

    def test_local_image_path_stays_inside_resource_root(self) -> None:
        path = _local_image_path("/resource_pic/example/image.jpg")
        self.assertTrue(path.is_relative_to(RESOURCE_PIC_ROOT.resolve()))
        with self.assertRaises(HTTPException):
            _local_image_path("/resource_pic/../backend/.env")

    def test_remote_image_has_no_local_path(self) -> None:
        self.assertIsNone(_local_image_path("https://example.test/image.jpg"))


if __name__ == "__main__":
    unittest.main()
