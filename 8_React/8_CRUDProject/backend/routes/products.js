import express from "express"
import mongoose from "mongoose"
import Product from "../models/Product.js"


// Router 객체 생성
const router = express.Router()

// 상품 조회
router.get("/", async(req, res) => {
    try{
        // Product 모델을 사용해 데이터베이스에서 모든 상품을 찾고, 생성일 기준 최신순(-1)으로 정렬하여 products 변수에 저장
        const products = await Product.find().sort({createdAt: -1})
        res.status(200).json(products)
    } catch(error) {
        console.error("상품 조회 오류", error)
        res.status(500).json({
            message:"상품 목록을 불러오지 못했습니다"
        })
    }
})

// 특정 상품 조회
router.get("/:id", async(req, res) => {
    try{
        //클라이언트가 URL 경로로 보낸 id 값을 구조 분해 할당으로 추출
        const {id} = req.params
        //만약 전달받은 id가 MongoDB 고유 ID 형식(ObjectId)에 맞지 않는다면 
        if(!mongoose.isValidObjectId(id)) {
            return res.status(400).json({
                message: "올바르지 않은 상품 ID"
            })
        }
        //Product 모델을 사용해 데이터베이스에서 해당 ID를 가진 상품 하나를 찾아 product 변수에 저장
        // findById : 기본 내장 매서드
        const product = await Product.findById(id)
        //만약 해당 ID를 가진 상품이 데이터베이스에 존재하지 않는다면(null이라면)
        if(!product){
            return res.status(404).json({
                message: "상품을 찾을 수 없습니다"
            })
        }
        res.status(200).json(product)
    } catch(error) {
        console.error("상품 상세 조회 오류", error)
        res.status(500).json({
            message:"상품 정보를 불러오지 못했습니다"
        })
    }
})

// 상품 등록
//POST 방식, '/' 경로로 요청이 들어왔을 때 실행될 라우트 생성
router.post("/", async(req, res) => {
    try {
        const {name, price} = req.body
        if(!name || price === undefined) {
            return res.status(400).json ({
                message: "상품명과 가격을 입력해주새요"
            })
        }
        //mongoose 모델(Product)을 이용해 입력받은 name과 price 데이터로 새로운 상품 문서를 MongoDB에 생성(저장)
        // .create() : 데이터베이스에 새로운 데이터를 생성, 추가
        const product = await Product.create({
            name, price
        })
        res.status(201).json(product)
    } catch (error) {
        console.error("상품 등록 오류: ", error)
        res.status(400).json({
            message: "상품을 등록하지 못했습니다",
            error: error.message
        })
    }
})

// 상품 수정    
router.put("/:id", async(req, res) => {
    try{
        const {id} = req.params
        //전달된 상품 ID와, 수정할 내용이 담긴 요청 본문에서 name, price를 추출
        const {name, price} = req.body
        // 만약 전달받은 id가 MongoDB 고유 ID 형식에 맞지 않는다면
        if(!mongoose.isValidObjectId(id)) {
            return res.status(400).json({
                message: "올바르지 않은 상품 ID"
            })
        }
        // 수정할 데이터로 이름이나 가격이 아예 누락되어 있다면
        if(!name||price === undefined) {
            return res.status(400).json({
                message: "상품명과 가격을 입력해주세요"
            })
        }

        // MongoDB에서 해당 ID의 상품을 찾아 새로운 값({name, price})으로 수정
        // new: true => 수정은 완료됐지만 수정 후의 데이터 반환을 true해서 반환해줌
        // runValidators: true => 스키마의 유효성 검사도 함께 수행하라는 의미
        const updateProduct = await Product.findByIdAndUpdate(
            id, {name, price}, {new: true, runValidators: true}
        )

        // 만약 수정하려는 ID를 가진 상품이 데이터베이스에 존재하지 않는다면
        if(!updateProduct) {
            return res.status(404).json({
                message: "수정할 상품을 찾을 수 없습니다"
            })
        }

        res.status(200).json(updateProduct)
    } catch(error) {
        console.error("상품 수정 오류", error)
        res.status(400).json({
            message:"상품 수정하지 못했습니다",
            error: error.message
        })
    }
})

// 상품 삭제
// 상품 삭제
router.delete("/:id", async (req, res) => {
    try {
        const { id } = req.params
        if (!mongoose.isValidObjectId(id)) {
            return res.status(400).json({
                message: "올바르지 않은 상품 ID입니다."
            })
        }

        const deleteProduct = await Product.findByIdAndDelete(id)
        if(!deleteProduct){
            return res.status(404).json({
                message: "삭제할 상품을 찾을 수 없습니다."
            })
        }

        res.status(200).json({
            message: "상품이 삭제되었습니다.",
            product: deleteProduct
        })
    } catch (error) {
        console.error("상품 삭제 오류: ", error)
        res.status(500).json({
            message: "상품을 삭제하지 못했습니다."
        })
    }
})

export default router