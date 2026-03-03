from typing import List

from fastapi import APIRouter, Depends, HTTPException, Path, status
from sqlalchemy.ext.asyncio import AsyncSession

from app import service, schemas
from app.actions import ResourceAction
from app.authorization import require
from app.data_session import get_db
from app.dependencies import current_resource
from app.exceptions.persoon import EXC_MSG_PERSOON_NOT_FOUND
from app.responses import GENERIC_RESPONSES


async def _load_persoon(
    persoon_id: int = Path(...),
    db: AsyncSession = Depends(get_db),
):
    persoon = await service.get_persoon(db, persoon_id)
    if not persoon:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=EXC_MSG_PERSOON_NOT_FOUND,
        )
    current_resource.set(persoon)


def _respond(persoon):
    return schemas.to_persoon_response(persoon).model_dump(mode="json")


router = APIRouter(
    prefix="/personen",
    tags=["personen"],
    responses={
        401: GENERIC_RESPONSES[401],
        403: GENERIC_RESPONSES[403],
    },
)


@router.post(
    "",
    response_model=schemas.PersoonResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require(["personen:write"], ResourceAction.CREATE))],
)
async def create_persoon(
    data: schemas.PersoonCreate,
    db: AsyncSession = Depends(get_db),
):
    return _respond(await service.create_persoon(db, data))


@router.get(
    "",
    response_model=List[schemas.PersoonResponse],
    dependencies=[Depends(require(["me"]))],
)
async def list_personen(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
):
    return [_respond(p) for p in await service.get_personen(db, skip, limit)]


@router.get(
    "/{persoon_id}",
    response_model=schemas.PersoonResponse,
    responses={404: GENERIC_RESPONSES[404]},
)
async def get_persoon(
    _load=Depends(_load_persoon),
    _auth=Depends(require(["me"], ResourceAction.READ)),
):
    return _respond(current_resource.get())


@router.put(
    "/{persoon_id}",
    response_model=schemas.PersoonResponse,
    responses={404: GENERIC_RESPONSES[404]},
)
async def update_persoon(
    data: schemas.PersoonUpdate,
    _load=Depends(_load_persoon),
    _auth=Depends(require(["personen:edit"], ResourceAction.EDIT)),
    db: AsyncSession = Depends(get_db),
):
    return _respond(await service.update_persoon(db, data))


@router.delete(
    "/{persoon_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={404: GENERIC_RESPONSES[404]},
)
async def delete_persoon(
    _load=Depends(_load_persoon),
    _auth=Depends(require(["personen:write"], ResourceAction.DELETE)),
    db: AsyncSession = Depends(get_db),
):
    await service.delete_persoon(db)