from flask import Flask
from flask_cors import CORS
from app.config import Config
from app.database import Database

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # Initialize CORS
    CORS(app)
    
    # Initialize Database
    Database.initialize()
    
    # Register Blueprints
    from app.routes.auth_routes import auth_bp
    from app.routes.article_routes import article_bp
    from app.routes.comment_routes import comment_bp
    from app.routes.friend_routes import friend_bp
    from app.routes.notification_routes import notification_bp
    from app.routes.message_routes import message_bp
    
    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(article_bp, url_prefix='/api/articles')
    app.register_blueprint(comment_bp, url_prefix='/api/comments')
    app.register_blueprint(friend_bp, url_prefix='/api/friends')
    app.register_blueprint(notification_bp, url_prefix='/api/notifications')
    app.register_blueprint(message_bp, url_prefix='/api/messages')

    # Ensure upload folder exists
    import os
    if not os.path.exists(app.config['UPLOAD_FOLDER']):
        os.makedirs(app.config['UPLOAD_FOLDER'])

    # Serve static files
    from flask import send_from_directory
    @app.route('/uploads/<path:filename>')
    def uploaded_file(filename):
        return send_from_directory(app.config['UPLOAD_FOLDER'], filename)
    
    @app.route('/health')
    def health_check():
        return {"status": "healthy", "service": "blog-backend"}, 200

    return app
