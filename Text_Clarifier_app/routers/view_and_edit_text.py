@router.get("/text/{text_id}", response_class=HTMLResponse)
async def view_text(
    request: Request,
    text_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(require_auth_user)
):
    text = await db.get(Text, text_id)
    if not text:
        raise HTTPException(status_code=404, detail="Текст не найден")

    return templates.TemplateResponse("text_view.html", {"request": request, "text": text})

