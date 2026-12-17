import React from "react"

export default function Avatar({ image, isNew}) { //image경로, 새이미지인지 예전이미지인지 f/t
    return(
        <div className="avatar">
            <img className="photo" src={image} alt="사진"/>
            {isNew && <span className="new">New</span>}
        
        </div>
    )
}