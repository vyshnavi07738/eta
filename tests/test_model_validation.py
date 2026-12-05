import io
import unittest

from PIL import Image

from food_app.model import MAX_IMAGE_BYTES, validate_image


def image_bytes(image_format="JPEG"):
    output = io.BytesIO()
    Image.new("RGB", (8, 8), color=(30, 120, 80)).save(output, format=image_format)
    return output.getvalue()


class ImageValidationTests(unittest.TestCase):
    def test_supported_image_is_converted_to_rgb(self):
        image = validate_image(image_bytes("PNG"))
        self.assertEqual(image.mode, "RGB")
        self.assertEqual(image.size, (8, 8))

    def test_rejects_unsupported_format(self):
        with self.assertRaisesRegex(ValueError, "Supported image types"):
            validate_image(image_bytes("TIFF"))

    def test_rejects_empty_and_oversized_uploads(self):
        with self.assertRaisesRegex(ValueError, "empty"):
            validate_image(b"")
        with self.assertRaisesRegex(ValueError, "12 MB"):
            validate_image(b"x" * (MAX_IMAGE_BYTES + 1))


if __name__ == "__main__":
    unittest.main()
