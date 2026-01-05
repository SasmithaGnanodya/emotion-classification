import React, { useState } from 'react';

const ImageUpload = ({ onImageSelect }) => {
    const [preview, setPreview] = useState(null);

    const handleFileChange = (e) => {
        const file = e.target.files[0];
        if (file) {
            setPreview(URL.createObjectURL(file));
            onImageSelect(file);
        }
    };

    return (
        <div className="upload-zone">
            <input
                type="file"
                accept="image/*"
                onChange={handleFileChange}
                style={{ display: 'none' }}
                id="file-input"
            />
            <label htmlFor="file-input" style={{ cursor: 'pointer', display: 'block' }}>
                {preview ? (
                    <img src={preview} alt="Preview" className="preview-image" />
                ) : (
                    <div>
                        <p>Click to Upload Dog Image</p>
                        <span>🐶</span>
                    </div>
                )}
            </label>
        </div>
    );
};

export default ImageUpload;
