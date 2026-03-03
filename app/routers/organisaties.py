from typing import List

from fastapi import APIRouter, Depends, HTTPException, Path, status
from sqlalchemy.ext.asyncio import AsyncSession

from app import service, schemas
from app.actions import ResourceAction
from app.authorization import require
from app.data_session import get_db
from app.dependencies import current_resource
from app.exceptions.organisatie import EXC_MSG_ORGANISATIE_NOT_FOUND
from app.responses import GENERIC_RESPONSES


async def _load_organisatie(
    organisatie_id: int = Path(...),
    db: AsyncSession = Depends(get_db),
):
    organisatie = await service.get_organisatie(db, organisatie_id)
    if not organisatie:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=EXC_MSG_ORGANISATIE_NOT_FOUND,
        )
    current_resource.set(organisatie)


def _respond(organisatie):
    return schemas.to_organisatie_response(organisatie).model_dump(mode="json")


router = APIRouter(
    prefix="/organisaties",
    tags=["organisaties"],
    responses={
        401: GENERIC_RESPONSES[401],
        403: GENERIC_RESPONSES[403],
    },
)


@router.post(
    "",
    response_model=schemas.OrganisatieResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require(["organisaties:write"], ResourceAction.CREATE))],
)
async def create_organisatie(
    data: schemas.OrganisatieCreate,
    db: AsyncSession = Depends(get_db),
):
    return _respond(await service.create_organisatie(db, data))


@router.get(
    "",
    response_model=List[schemas.OrganisatieResponse],
    dependencies=[Depends(require(["me"]))],
)
async def list_organisaties(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
):
    return [_respond(o) for o in await service.get_organisaties(db, skip, limit)]


@router.get(
    "/{organisatie_id}",
    response_model=schemas.OrganisatieResponse,
    responses={404: GENERIC_RESPONSES[404]},
)
async def get_organisatie(
    _load=Depends(_load_organisatie),
    _auth=Depends(require(["me"], ResourceAction.READ)),
):
    return _respond(current_resource.get())


@router.put(
    "/{organisatie_id}",
    response_model=schemas.OrganisatieResponse,
    responses={404: GENERIC_RESPONSES[404]},
)
async def update_organisatie(
    data: schemas.OrganisatieUpdate,
    _load=Depends(_load_organisatie),
    _auth=Depends(require(["organisaties:edit"], ResourceAction.EDIT)),
    db: AsyncSession = Depends(get_db),
):
    return _respond(await service.update_organisatie(db, data))


@router.delete(
    "/{organisatie_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    responses={404: GENERIC_RESPONSES[404]},
)
async def delete_organisatie(
    _load=Depends(_load_organisatie),
    _auth=Depends(require(["organisaties:write"], ResourceAction.DELETE)),
    db: AsyncSession = Depends(get_db),
):
    await service.delete_organisatie(db)