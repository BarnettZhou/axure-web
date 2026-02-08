from flask import render_template, request
from app import create_app
from .models import Project
from sqlalchemy import or_

app = create_app()

# 网站首页
@app.route('/')
def web_index():
    """网站首页"""
    page = request.args.get('page', 1, type=int)
    per_page = request.args.get('per_page', 10, type=int)
    search = request.args.get('search', '').strip()

    query = Project.query.order_by(Project.updated_at.desc())

    if search:
        search_filter = or_(
            Project.name.ilike(f'%{search}%'),
            Project.object_id.ilike(f'%{search}%')
        )
        query = query.filter(search_filter)

    try:
        pagination = query.paginate(
            page=page,
            per_page=per_page,
            error_out=False
        )
    except Exception as e:
        app.logger.error(f"分页错误: {str(e)}")
        pagination = Project.query.paginate(page=1, per_page=per_page)

    return render_template('index.html', 
                        projects=pagination.items,
                        pagination=pagination,
                        search=search,
                        per_page=per_page)

if __name__ == '__main__':
    app.run(host='0.0.0.0')
