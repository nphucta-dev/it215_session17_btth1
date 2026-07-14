"""
Supply Chain Management System - SQLAlchemy ORM Models
Thiết kế mô hình thực thể: Warehouse, Package, Waybill, Truck
Quan hệ: 1-N (Warehouse-Package), 1-1 (Package-Waybill), N-N (Package-Truck)
"""

from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    String,
    Float,
    ForeignKey,
    Table,
)
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


# ---------------------------------------------------------------------------
# Bảng trung gian (Association Table) cho quan hệ N-N: Package <-> Truck
# ---------------------------------------------------------------------------
package_truck = Table(
    "package_truck",
    Base.metadata,
    Column("package_id", Integer, ForeignKey("packages.id"), primary_key=True),
    Column("truck_id", Integer, ForeignKey("trucks.id"), primary_key=True),
)


# ---------------------------------------------------------------------------
# Thực thể 1: Warehouse (Nhà kho)  --  quan hệ 1-N với Package
# ---------------------------------------------------------------------------
class Warehouse(Base):
    __tablename__ = "warehouses"

    id = Column(Integer, primary_key=True)
    warehouse_name = Column(String(255), nullable=False)
    location = Column(String(255), nullable=False)

    # Một Nhà kho có Nhiều Kiện hàng
    packages = relationship(
        "Package",
        back_populates="warehouse",
    )


# ---------------------------------------------------------------------------
# Thực thể 2: Package (Kiện hàng)
# ---------------------------------------------------------------------------
class Package(Base):
    __tablename__ = "packages"

    id = Column(Integer, primary_key=True)
    package_code = Column(String(100), nullable=False, unique=True)
    weight = Column(Float, nullable=False)

    # Khóa ngoại của quan hệ 1-N nằm ở bảng phía "Nhiều" (Package)
    warehouse_id = Column(Integer, ForeignKey("warehouses.id"), nullable=False)

    # Kiện hàng thuộc về Một Nhà kho duy nhất
    warehouse = relationship(
        "Warehouse",
        back_populates="packages",
    )

    # Kiện hàng sở hữu Một Vận đơn chi tiết duy nhất (1-1)
    waybill = relationship(
        "Waybill",
        back_populates="package",
        uselist=False,
    )

    # Kiện hàng được vận chuyển thông qua Nhiều Chuyến xe tải (N-N)
    trucks = relationship(
        "Truck",
        secondary=package_truck,
        back_populates="packages",
    )


# ---------------------------------------------------------------------------
# Thực thể 3: Waybill (Vận đơn chi tiết)  --  quan hệ 1-1 với Package
# ---------------------------------------------------------------------------
class Waybill(Base):
    __tablename__ = "waybills"

    id = Column(Integer, primary_key=True)
    tracking_number = Column(String(100), nullable=False)
    shipping_status = Column(String(50), nullable=False)

    # Khóa ngoại của quan hệ 1-1 phải có unique=True ở bảng phụ (Waybill)
    package_id = Column(
        Integer, ForeignKey("packages.id"), nullable=False, unique=True
    )

    # Tương ứng 1-1 với Package
    package = relationship(
        "Package",
        back_populates="waybill",
    )


# ---------------------------------------------------------------------------
# Thực thể 4: Truck (Xe tải vận chuyển)  --  quan hệ N-N với Package
# ---------------------------------------------------------------------------
class Truck(Base):
    __tablename__ = "trucks"

    id = Column(Integer, primary_key=True)
    license_plate = Column(String(20), nullable=False)

    # Một Xe tải có thể vận chuyển Nhiều Kiện hàng
    packages = relationship(
        "Package",
        secondary=package_truck,
        back_populates="trucks",
    )


# ---------------------------------------------------------------------------
# Khởi tạo kết nối & tạo bảng trong MySQL
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    # Điều chỉnh chuỗi kết nối cho phù hợp với môi trường MySQL của bạn
    # Cần cài driver: pip install pymysql --break-system-packages
    DATABASE_URL = "mysql+pymysql://user:password@localhost:3306/supply_chain_db"

    engine = create_engine(DATABASE_URL, echo=True)
    Base.metadata.create_all(engine)
    print("Đã tạo thành công các bảng: warehouses, packages, waybills, trucks, package_truck")
