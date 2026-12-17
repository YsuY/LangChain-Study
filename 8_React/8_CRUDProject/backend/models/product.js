import mongoose from "mongoose";

// 스키마 생성
const productSchema = new mongoose.Schema(
    // 키 설정
    {
        name: {
            type: String,
            // 꼭 들어가야 되는지 안 들어가도 되는지, true: 무조건 넣어줘야함
            required: [true, "상품명은 필수입니다"],
            // 앞뒤 공백 제거 
            trim: true
        },
        price: {
            type: Number,
            required: [true, "가격은 필수입니다"],
            // 최소값 설정
            min: [0, "가격은 0원 이상이어야 합니다"]
        }
    },
    // 생성됐을 때, 수정됐을 때의 시간
    {
        timestamps: true
    }
)

//Mongoose에서 스키마(설계도)를 바탕으로 실제 데이터베이스와 소통할 수 있는 모델(Model) 객체를 생성
// Product라는 이름으로 productSchema 설정
const Product = mongoose.model("Product", productSchema)

export default Product