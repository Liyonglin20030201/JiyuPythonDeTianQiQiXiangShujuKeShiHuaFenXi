from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List, Optional

from app.database import get_db, City, User
from app.schemas import CityCreate, CityUpdate, CityResponse
from app.auth import get_current_active_user, get_current_admin

router = APIRouter(prefix="/cities", tags=["城市管理"])


@router.get("/", response_model=List[CityResponse])
def get_cities(
    skip: int = 0,
    limit: int = 100,
    is_hot: Optional[bool] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    query = db.query(City)
    if is_hot is not None:
        query = query.filter(City.is_hot == is_hot)
    
    cities = query.offset(skip).limit(limit).all()
    return cities


@router.get("/search", response_model=List[CityResponse])
def search_cities(
    keyword: str,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    cities = db.query(City).filter(
        City.city_name.contains(keyword) |
        City.province.contains(keyword)
    ).all()
    return cities


@router.get("/{city_id}", response_model=CityResponse)
def get_city(
    city_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    city = db.query(City).filter(City.id == city_id).first()
    if not city:
        raise HTTPException(status_code=404, detail="城市不存在")
    return city


@router.post("/", response_model=CityResponse, status_code=status.HTTP_201_CREATED)
def create_city(
    city_data: CityCreate,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):
    existing = db.query(City).filter(City.city_code == city_data.city_code).first()
    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="城市代码已存在"
        )
    
    city = City(**city_data.model_dump())
    db.add(city)
    db.commit()
    db.refresh(city)
    return city


@router.put("/{city_id}", response_model=CityResponse)
def update_city(
    city_id: int,
    city_data: CityUpdate,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):
    city = db.query(City).filter(City.id == city_id).first()
    if not city:
        raise HTTPException(status_code=404, detail="城市不存在")
    
    update_data = city_data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(city, key, value)
    
    db.commit()
    db.refresh(city)
    return city


@router.delete("/{city_id}")
def delete_city(
    city_id: int,
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):
    city = db.query(City).filter(City.id == city_id).first()
    if not city:
        raise HTTPException(status_code=404, detail="城市不存在")
    
    db.delete(city)
    db.commit()
    return {"message": "城市已删除"}


@router.post("/batch", response_model=List[CityResponse])
def batch_create_cities(
    cities_data: List[CityCreate],
    db: Session = Depends(get_db),
    current_admin: User = Depends(get_current_admin)
):
    created_cities = []
    for city_data in cities_data:
        existing = db.query(City).filter(City.city_code == city_data.city_code).first()
        if existing:
            continue
        city = City(**city_data.model_dump())
        db.add(city)
        created_cities.append(city)
    
    db.commit()
    for city in created_cities:
        db.refresh(city)
    
    return created_cities
