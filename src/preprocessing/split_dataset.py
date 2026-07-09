from pathlib import Path
import random
import shutil

from sklearn.model_selection import train_test_split

from src.utils.logger import Logger
from src.utils.config import ConfigLoader

logger=Logger.get_logger(__name__)
class DatasetSplitter:
    
   # Splits the raw images dataset into train,validation,
   # test directories.
    VALID_EXTENSION={".jpg",".jpeg",".png"}
       
    
    def __init__(
        self,
        raw_data_path,
        processed_data_path,
        train_size=0.70,
        val_size=0.15,
        test_size=0.15,
        random_seed=42,
    ):
        self.raw_data_path = Path(raw_data_path)
        self.processed_data_path = Path(processed_data_path)

        self.train_size = train_size
        self.val_size = val_size
        self.test_size = test_size

        self.random_seed = random_seed

        total=train_size+val_size+test_size
        if abs(total - 1.0) > 1e-6:
            raise ValueError(
                "train_size + val_size + test_size must equal 1.0"
            )

    def create_directories(self):

        for split in ["train", "val", "test"]:
            (self.processed_data_path / split).mkdir(
                parents=True,
                exist_ok=True
            )

    def split(self):
        #perform train,validation and test split
        logger.info("Creating output directories...")
        random.seed(self.random_seed)

        self.create_directories()
        logger.info("Starting dataset split...")
        classes = sorted(
            [
                folder
                for folder in self.raw_data_path.iterdir()
                if folder.is_dir()
            ]
        )
       # print(classes)

        for class_folder in classes:
            
            logger.info(f"\nProcessing Class:{class_folder.name}")

            images = [
                file
                for file in class_folder.rglob("*")
                if file.is_file() and file.suffix.lower() in self.VALID_EXTENSION
            ]
            #Debugging
            logger.info(f"{class_folder.name}: {len(images)} images found")
            #skip empty folders
            if len(images) == 0:
                logger.warning(f"Skipping {class_folder.name}: no images found")
                continue
            
            train_images, temp_images = train_test_split(
                images,
                train_size=self.train_size,
                random_state=self.random_seed,
                shuffle=True,
            )

            val_ratio = self.val_size / (self.val_size + self.test_size)

            val_images, test_images = train_test_split(
                temp_images,
                train_size=val_ratio,
                random_state=self.random_seed,
                shuffle=True,
            )

            self.copy_images(
                train_images,
                self.processed_data_path / "train" / class_folder.name,
            )

            self.copy_images(
                val_images,
                self.processed_data_path / "val" / class_folder.name,
            )

            self.copy_images(
                test_images,
                self.processed_data_path / "test" / class_folder.name,
            )

            logger.info(
                f"{class_folder.name} -> "
                f"Train:{len(train_images)} "
                f"Val:{len(val_images)} "
                f"Test:{len(test_images)}"
            )
            logger.info("=" * 60)
        logger.info("Dataset splitting completed successfully.")
        logger.info("=" * 60)

    @staticmethod
    def copy_images(images, destination):

        destination.mkdir(
            parents=True,
            exist_ok=True
        )

        for image in images:

            shutil.copy2(
                image,
                destination / image.name
            )


if __name__ == "__main__":
    
    config=ConfigLoader().get()

    splitter = DatasetSplitter(
    raw_data_path=config["dataset"]["raw_data_path"],
    processed_data_path=config["dataset"]["processed_data_path"],
    train_size=config["dataset"]["train_split"],
    val_size=config["dataset"]["validation_split"],
    test_size=config["dataset"]["test_split"],
    random_seed=config["project"]["random_seed"],
)

    splitter.split()