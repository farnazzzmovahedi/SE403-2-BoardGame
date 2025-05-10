<template>
<div class= "flex w-full h-full">
    <div class="flex w-full gap-10">
        <el-card style="border-radius: 40px;" class="flex w-[70%] h-[70%]">
        <h1>درآمد کافه</h1>
        </el-card>
    
        <el-card class="flex w-1/4 h-[90%]" style="border-radius: 40px;">
            <h1>محبوب ترین‌ها</h1>
        </el-card>
 
    </div>
</div>
</template>

<script setup>
import { onMounted, ref } from "vue";
import { ElCard, ElDivider } from "element-plus";
</script>
