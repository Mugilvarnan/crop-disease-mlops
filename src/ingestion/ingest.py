from pathlib import Path
from collections import Counter
from PIL import Image
from src.utils.logger import Logger
from src.utils.config import ConfigLoader
logger = Logger.get_logger(__name__)


class DataIngestion:
    """
    Reads and validates an image dataset.
    """

    VALID_EXTENSIONS = {".jpg", ".jpeg", ".png"}

    def __init__(self, dataset_path: str):
        self.dataset_path = Path(dataset_path)

        if not self.dataset_path.exists():
            raise FileNotFoundError(
                f"Dataset path does not exist: {self.dataset_path}"
            )

        if not self.dataset_path.is_dir():
            raise NotADirectoryError(
                f"{self.dataset_path} is not a directory."
            )

        self.class_names = []

    def get_classes(self):
        """
        Read all class folders.
        """

        self.class_names = sorted(
            [
                folder.name
                for folder in self.dataset_path.iterdir()
                if folder.is_dir()
            ]
        )

        logger.info("Found %d classes.", len(self.class_names))

        return self.class_names

    def get_image_paths(self):
        """
        Collect all valid image paths.
        """

        image_paths = []

        for extension in self.VALID_EXTENSIONS:
            image_paths.extend(
                self.dataset_path.rglob(f"*{extension}")
            )

        logger.info(
            "Collected %d images.",
            len(image_paths)
        )

        return image_paths

    def validate_images(self):
        """
        Validate every image using Pillow.
        """

        valid_images = []
        invalid_images = []

        for image_path in self.get_image_paths():

            try:
                with Image.open(image_path) as img:
                    img.verify()

                valid_images.append(image_path)

            except Exception:
                invalid_images.append(image_path)

        logger.info(
            "Valid Images   : %d",
            len(valid_images)
        )

        logger.info(
            "Invalid Images : %d",
            len(invalid_images)
        )

        return valid_images, invalid_images

    def class_distribution(self):
        """
        Count number of images per class.
        """

        counter = Counter()

        for image_path in self.get_image_paths():

            class_name = image_path.parent.name
            counter[class_name] += 1

        return counter

    def dataset_summary(self):
        """
        Print dataset summary.
        """

        classes = self.get_classes()

        images = self.get_image_paths()

        valid, invalid = self.validate_images()

        distribution = self.class_distribution()

        logger.info("=" * 60)
        logger.info("DATASET SUMMARY")
        logger.info("=" * 60)

        logger.info("Dataset Path : %s", self.dataset_path)

        logger.info("Classes      : %d", len(classes))

        logger.info("Images       : %d", len(images))

        logger.info("Valid Images : %d", len(valid))

        logger.info("Invalid      : %d", len(invalid))

        logger.info("-" * 60)

        for cls, count in sorted(distribution.items()):
            logger.info("%-35s %5d", cls, count)

        logger.info("=" * 60)


if __name__ == "__main__":
    config=ConfigLoader().get()
    

    ingestion = DataIngestion(config["dataset"]["raw_data_path"])

    ingestion.dataset_summary()