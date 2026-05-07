import os
from flask import Blueprint, render_template, redirect, url_for, request, session, flash, send_from_directory
from werkzeug.utils import secure_filename
from functools import wraps
from models import db, Note, User, Tag, Comment, Rating
from forms import UploadNoteForm, EditNoteForm, CommentForm, RatingForm
from config import Config

notes_bp = Blueprint('notes', __name__, url_prefix='/notes')


def login_required(f):
    """Decorator to require login"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login to access this page.', 'warning')
            return redirect(url_for('auth.login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function


def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in Config.ALLOWED_EXTENSIONS


@notes_bp.route('/upload', methods=['GET', 'POST'])
@login_required
def upload():
    """Upload a new note"""
    form = UploadNoteForm()
    
    if form.validate_on_submit():
        try:
            file = request.files['file']
            
            if file and allowed_file(file.filename):
                # Generate secure filename
                filename = secure_filename(file.filename)
                # Make filename unique
                base, ext = os.path.splitext(filename)
                counter = 1
                while os.path.exists(os.path.join(Config.UPLOAD_FOLDER, filename)):
                    filename = f"{base}_{counter}{ext}"
                    counter += 1
                
                # Save file
                filepath = os.path.join(Config.UPLOAD_FOLDER, filename)
                file.save(filepath)
                file_size = os.path.getsize(filepath)
                
                # Create note record
                note = Note(
                    title=form.title.data,
                    subject=form.subject.data,
                    description=form.description.data,
                    filename=filename,
                    file_size=file_size,
                    is_public=form.is_public.data,
                    user_id=session['user_id']
                )
                
                db.session.add(note)
                db.session.commit()
                
                flash('Note uploaded successfully!', 'success')
                return redirect(url_for('main.dashboard'))
            else:
                flash('Invalid file type. Only PDF, TXT, DOC, and DOCX files are allowed.', 'error')
        
        except Exception as e:
            db.session.rollback()
            flash(f'Error uploading file: {str(e)}', 'error')
    
    return render_template('upload.html', form=form)


@notes_bp.route('/<int:note_id>')
def view(note_id):
    """View a single note"""
    note = Note.query.get_or_404(note_id)
    
    # Check permissions
    if not note.is_public and (not session or session.get('user_id') != note.user_id):
        flash('You do not have permission to view this note.', 'error')
        return redirect(url_for('main.home'))
    
    # Increment view counter (separate from downloads)
    try:
        note.views = (note.views or 0) + 1
        db.session.commit()
    except Exception:
        db.session.rollback()
    
    comment_form = CommentForm()
    comments = Comment.query.filter_by(note_id=note_id).order_by(Comment.created_at.desc()).all()

    # Rating info
    rating_form = RatingForm()
    user_rating = None
    if session.get('user_id'):
        user_rating = Rating.query.filter_by(user_id=session['user_id'], note_id=note_id).first()

    return render_template('note_detail.html', note=note, comment_form=comment_form, form=comment_form,
                           comments=comments, rating_form=rating_form, user_rating=user_rating)


@notes_bp.route('/<int:note_id>/edit', methods=['GET', 'POST'])
@login_required
def edit(note_id):
    """Edit a note"""
    note = Note.query.get_or_404(note_id)
    
    # Check if user owns the note
    if note.user_id != session['user_id']:
        flash('You do not have permission to edit this note.', 'error')
        return redirect(url_for('main.dashboard'))
    
    form = EditNoteForm()
    
    if form.validate_on_submit():
        try:
            note.title = form.title.data
            note.subject = form.subject.data
            note.description = form.description.data
            note.is_public = form.is_public.data
            
            db.session.commit()
            flash('Note updated successfully!', 'success')
            return redirect(url_for('notes.view', note_id=note.id))
        except Exception as e:
            db.session.rollback()
            flash(f'Error updating note: {str(e)}', 'error')
    
    elif request.method == 'GET':
        form.title.data = note.title
        form.subject.data = note.subject
        form.description.data = note.description
        form.is_public.data = note.is_public
    
    return render_template('edit_note.html', form=form, note=note)


@notes_bp.route('/<int:note_id>/delete', methods=['POST'])
@login_required
def delete(note_id):
    """Delete a note"""
    note = Note.query.get_or_404(note_id)
    
    # Check if user owns the note
    if note.user_id != session['user_id']:
        flash('You do not have permission to delete this note.', 'error')
        return redirect(url_for('main.dashboard'))
    
    try:
        # Delete file
        filepath = os.path.join(Config.UPLOAD_FOLDER, note.filename)
        if os.path.exists(filepath):
            os.remove(filepath)
        
        # Delete note from database
        db.session.delete(note)
        db.session.commit()
        
        flash('Note deleted successfully!', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting note: {str(e)}', 'error')
    
    return redirect(url_for('main.dashboard'))


@notes_bp.route('/<int:note_id>/comment', methods=['POST'])
@login_required
def add_comment(note_id):
    """Add a comment to a note"""
    note = Note.query.get_or_404(note_id)
    form = CommentForm()
    
    if form.validate_on_submit():
        try:
            comment = Comment(
                content=form.content.data,
                user_id=session['user_id'],
                note_id=note_id
            )
            db.session.add(comment)
            db.session.commit()
            flash('Comment added successfully!', 'success')
        except Exception as e:
            db.session.rollback()
            flash(f'Error adding comment: {str(e)}', 'error')
    
    return redirect(url_for('notes.view', note_id=note_id))



@notes_bp.route('/<int:note_id>/rate', methods=['POST'])
@login_required
def rate_note(note_id):
    """Submit or update a rating for a note"""
    note = Note.query.get_or_404(note_id)
    form = RatingForm()

    if form.validate_on_submit():
        try:
            stars = int(form.stars.data)
            # ensure 1-5
            if stars < 1 or stars > 5:
                flash('Invalid rating value.', 'error')
                return redirect(url_for('notes.view', note_id=note_id))

            existing = Rating.query.filter_by(user_id=session['user_id'], note_id=note_id).first()
            if existing:
                existing.stars = stars
                flash('Your rating has been updated.', 'success')
            else:
                r = Rating(stars=stars, user_id=session['user_id'], note_id=note_id)
                db.session.add(r)
                flash('Thanks for rating!', 'success')

            db.session.commit()
        except Exception as e:
            db.session.rollback()
            flash(f'Error saving rating: {e}', 'error')

    return redirect(url_for('notes.view', note_id=note_id))


@notes_bp.route('/download/<filename>')
def download(filename):
    """Download a note file"""
    try:
        # Security check: validate filename
        filename = secure_filename(filename)
        filepath = os.path.join(Config.UPLOAD_FOLDER, filename)
        
        # Check if file exists
        if not os.path.exists(filepath):
            flash('File not found.', 'error')
            return redirect(url_for('main.home'))
        
        # Check permissions
        note = Note.query.filter_by(filename=filename).first_or_404()
        if not note.is_public and (not session or session.get('user_id') != note.user_id):
            flash('You do not have permission to download this file.', 'error')
            return redirect(url_for('main.home'))
        
        # increment downloads count on successful download
        try:
            note.downloads = (note.downloads or 0) + 1
            db.session.commit()
        except Exception:
            db.session.rollback()
        return send_from_directory(Config.UPLOAD_FOLDER, filename, as_attachment=True)
    
    except Exception as e:
        flash(f'Error downloading file: {str(e)}', 'error')
        return redirect(url_for('main.home'))


@notes_bp.route('/search')
def search():
    """Search for notes"""
    query = request.args.get('q', '').strip()
    page = request.args.get('page', 1, type=int)
    
    if not query:
        return redirect(url_for('main.home'))
    
    # Search in public notes
    notes = Note.query.filter(
        Note.is_public == True,
        (Note.title.ilike(f'%{query}%') | 
         Note.subject.ilike(f'%{query}%') |
         Note.description.ilike(f'%{query}%'))
    ).order_by(Note.created_at.desc()).paginate(page=page, per_page=12)
    
    return render_template('search_results.html', notes=notes, query=query)
