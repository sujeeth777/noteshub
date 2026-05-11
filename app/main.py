from flask import Blueprint, render_template, session, redirect, url_for, request, flash, jsonify
from functools import wraps
from datetime import datetime
from models import db, Note, User
from forms import SearchForm

main_bp = Blueprint('main', __name__)


def login_required(f):
    """Decorator to require login"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login to access this page.', 'warning')
            return redirect(url_for('auth.login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function


@main_bp.route('/')
def home():
    """Home page"""
    # Get statistics
    total_users = User.query.count()
    total_notes = Note.query.filter_by(is_public=True).count()
    total_downloads = db.session.query(db.func.sum(Note.downloads)).filter_by(is_public=True).scalar() or 0
    
    # Get popular notes
    popular_notes = Note.query.filter_by(is_public=True).order_by(
        Note.downloads.desc()
    ).limit(6).all()
    
    # Get recent notes
    recent_notes = Note.query.filter_by(is_public=True).order_by(
        Note.created_at.desc()
    ).limit(6).all()
    
    return render_template(
        'index.html',
        total_users=total_users,
        total_notes=total_notes,
        total_downloads=total_downloads,
        popular_notes=popular_notes,
        recent_notes=recent_notes
    )


@main_bp.route('/dashboard')
@login_required
def dashboard():
    """User dashboard - show their notes"""
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '').strip()
    
    user = User.query.get(session['user_id'])
    
    if search:
        notes = user.notes.filter(
            (Note.title.ilike(f'%{search}%') | 
             Note.subject.ilike(f'%{search}%'))
        ).order_by(Note.created_at.desc()).paginate(page=page, per_page=12)
    else:
        notes = user.notes.order_by(Note.created_at.desc()).paginate(page=page, per_page=12)
    
    return render_template('dashboard.html', notes=notes, search=search)


@main_bp.route('/explore')
def explore():
    """Explore public notes"""
    page = request.args.get('page', 1, type=int)
    sort = request.args.get('sort', 'recent')  # recent or popular
    search = request.args.get('search', '').strip()
    
    query = Note.query.filter_by(is_public=True)
    
    # Apply search filter
    if search:
        query = query.filter(
            (Note.title.ilike(f'%{search}%') | 
             Note.subject.ilike(f'%{search}%') |
             Note.description.ilike(f'%{search}%'))
        )
    
    # Apply sorting
    if sort == 'popular':
        query = query.order_by(Note.downloads.desc())
    else:
        query = query.order_by(Note.created_at.desc())
    
    notes = query.paginate(page=page, per_page=12)
    
    return render_template('explore.html', notes=notes, search=search, sort=sort)


@main_bp.route('/profile/<username>')
def profile(username):
    """View user profile"""
    user = User.query.filter_by(username=username).first_or_404()
    page = request.args.get('page', 1, type=int)
    
    # Get user's public notes
    notes = user.notes.filter_by(is_public=True).order_by(
        Note.created_at.desc()
    ).paginate(page=page, per_page=12)
    
    # Get statistics
    total_notes = user.notes.filter_by(is_public=True).count()
    total_downloads = db.session.query(db.func.sum(Note.downloads)).filter(
        Note.user_id == user.id,
        Note.is_public == True
    ).scalar() or 0
    
    return render_template(
        'profile.html',
        user=user,
        notes=notes,
        total_notes=total_notes,
        total_downloads=total_downloads
    )


@main_bp.route('/my-profile')
@login_required
def my_profile():
    """View current user's profile"""
    user = User.query.get(session['user_id'])
    return redirect(url_for('main.profile', username=user.username))


@main_bp.route('/subjects')
def subjects():
    """Browse notes by subject"""
    page = request.args.get('page', 1, type=int)
    subject_filter = request.args.get('subject', '').strip()
    
    # Get all unique subjects
    all_subjects = db.session.query(Note.subject).filter_by(
        is_public=True
    ).distinct().all()
    all_subjects = [s[0] for s in all_subjects]
    
    # Filter notes by subject
    query = Note.query.filter_by(is_public=True)
    if subject_filter:
        query = query.filter_by(subject=subject_filter)
    
    notes = query.order_by(Note.created_at.desc()).paginate(page=page, per_page=12)
    
    return render_template('subjects.html', notes=notes, subjects=all_subjects, selected_subject=subject_filter)


@main_bp.route('/about')
def about():
    """About page"""
    return render_template('about.html')


@main_bp.errorhandler(404)
def page_not_found(error):
    """Handle 404 errors"""
    return render_template('404.html'), 404


@main_bp.errorhandler(403)
def forbidden(error):
    """Handle 403 errors"""
    return render_template('403.html'), 403


@main_bp.errorhandler(500)
def internal_error(error):
    """Handle 500 errors"""
    db.session.rollback()
    return render_template('500.html'), 500


@main_bp.route('/health')
def health():
    """Health check endpoint for load balancers and monitoring"""
    try:
        # Check database connection
        db.session.execute('SELECT 1')
        db_status = 'healthy'
    except Exception as e:
        db_status = 'unhealthy'

    status = 'healthy' if db_status == 'healthy' else 'degraded'

    return jsonify({
        'status': status,
        'timestamp': datetime.utcnow().isoformat(),
        'checks': {
            'database': db_status,
            'version': '1.0.0'
        }
    }), 200 if status == 'healthy' else 503
