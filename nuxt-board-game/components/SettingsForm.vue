<template>
  <div class="form-container">
    <!-- Profile picture -->
    <div class="flex justify-center mb-6">
      <el-avatar
        :size="200"
        src="/images/default-avatar.png"
        class="!bg-primary"
      />
    </div>

    <!-- Form -->
    <el-form :model="form" label-position="top">
      <el-form-item label="نام مسئول">
        <el-input
          v-model="form.name"
          :disabled="!isEditing.name"
          placeholder="نام شما"
          autocomplete="off"
        >
          <template #suffix>
            <el-element
              @click="toggleEdit('name')"
              class="cursor-pointer flex items-center justify-center ml-6"
            >
              <Icon
                class="text-[#A8ABB2]"
                size="25"
                name="material-symbols:ink-pen-sharp"
              ></Icon>
            </el-element>
          </template>
        </el-input>
      </el-form-item>

      <!-- Last Name field -->
      <el-form-item label="نام خانوادگی مسئول">
        <el-input
          v-model="form.lastName"
          :disabled="!isEditing.lastName"
          placeholder="نام خانوادگی شما"
          autocomplete="off"
        >
          <template #suffix>
            <el-element
              @click="toggleEdit('lastName')"
              class="cursor-pointer flex items-center justify-center ml-6"
            >
              <Icon
                class="text-[#A8ABB2]"
                size="25"
                name="material-symbols:ink-pen-sharp"
              ></Icon>
            </el-element>
          </template>
        </el-input>
      </el-form-item>

      <!-- Username field -->
      <el-form-item label="نام کاربری">
        <el-input
          v-model="form.username"
          :disabled="!isEditing.username"
          placeholder="نام کاربری شما"
          autocomplete="off"
        >
          <template #suffix>
            <el-element
              @click="toggleEdit('username')"
              class="cursor-pointer flex items-center justify-center ml-6"
            >
              <Icon
                class="text-[#A8ABB2]"
                size="25"
                name="material-symbols:ink-pen-sharp"
              ></Icon>
            </el-element>
          </template>
        </el-input>
      </el-form-item>

      <!-- Email field -->
      <el-form-item label="ایمیل">
        <el-input
          v-model="form.email"
          :disabled="!isEditing.email"
          placeholder="ایمیل شما"
        >
          <template #suffix>
            <el-element
              @click="toggleEdit('email')"
              class="cursor-pointer flex items-center justify-center"
            >
              <Icon
                class="text-[#A8ABB2]"
                size="25"
                name="material-symbols:ink-pen-sharp"
              />
            </el-element>
          </template>
        </el-input>
      </el-form-item>

      <!-- Password field -->
      <el-form-item label="رمز عبور">
        <el-input
          v-model="form.password"
          type="password"
          disabled
          placeholder="رمز عبور"
        >
          <template #suffix>
            <el-element
              @click="openPasswordModal"
              class="cursor-pointer flex items-center justify-center"
            >
              <Icon
                class="text-[#A8ABB2]"
                size="25"
                name="material-symbols:ink-pen-sharp"
              />
            </el-element>
          </template>
        </el-input>
      </el-form-item>

      <!-- Save button -->
      <el-form-item>
        <el-button
          type="primary"
          @click="save"
          class="w-full !h-10 !bg-primary hover:!bg-primary-shade-1 hover:!border-primary-shade-1 transition duration-500 ease-in-out"
        >
          ذخیره
        </el-button>
      </el-form-item>

      <!-- Logout button -->
      <el-form-item>
        <el-button
          @click="logout"
          class="w-full !h-10 !border-red-600 !text-red-600 !bg-transparent hover:!bg-red-600 hover:!text-white transition duration-500 ease-in-out"
        >
          خروج از حساب
        </el-button>
      </el-form-item>
    </el-form>

    <!-- Password Change Modal -->
    <el-dialog
      v-model="passwordModalVisible"
      title="تغییر رمز عبور"
      width="30%"
      class="rtl"
      :close-on-click-modal="false"
    >
      <el-form :model="passwordForm" label-position="top">
        <el-form-item label="رمز فعلی">
          <el-input
            v-model="passwordForm.currentPassword"
            type="password"
            placeholder="رمز فعلی خود را وارد کنید"
          />
        </el-form-item>
        <el-form-item label="رمز جدید">
          <el-input
            v-model="passwordForm.newPassword"
            type="password"
            placeholder="رمز جدید را وارد کنید"
          />
        </el-form-item>
        <el-form-item label="تایید رمز جدید">
          <el-input
            v-model="passwordForm.confirmPassword"
            type="password"
            placeholder="رمز جدید را مجدداً وارد کنید"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <div class="flex justify-between w-full">
          <el-button @click="passwordModalVisible = false">بستن</el-button>
          <el-button type="primary" @click="changePassword">ذخیره</el-button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, watchEffect } from "vue";
import { useAuth } from "~/composables/useAuth";
import { useRouter } from "vue-router";
import { ElMessage } from "element-plus";
import { useRuntimeConfig } from "#imports";

// State and composables
const { user, logout: authLogout } = useAuth();
const router = useRouter();

const form = ref({
  name: "",
  lastName: "",
  username: "",
  email: "",
  password: "",
});

// Password modal state
const passwordModalVisible = ref(false);
const passwordForm = ref({
  currentPassword: "",
  newPassword: "",
  confirmPassword: "",
});

// Editing state for each field
const isEditing = ref({
  name: false,
  lastName: false,
  username: false,
  email: false,
});

// Toggle edit mode for a specific field
const toggleEdit = (field) => {
  isEditing.value[field] = !isEditing.value[field];
};

// Open password change modal
const openPasswordModal = () => {
  passwordForm.value = {
    currentPassword: "",
    newPassword: "",
    confirmPassword: "",
  };
  passwordModalVisible.value = true;
};

// Handle password change
const changePassword = async () => {
  try {
    // Validation
    if (!passwordForm.value.currentPassword) {
      ElMessage.error("لطفاً رمز فعلی را وارد کنید");
      return;
    }
    
    if (!passwordForm.value.newPassword) {
      ElMessage.error("لطفاً رمز جدید را وارد کنید");
      return;
    }
    
    if (passwordForm.value.newPassword !== passwordForm.value.confirmPassword) {
      ElMessage.error("رمز جدید و تایید رمز جدید مطابقت ندارند");
      return;
    }

    const token = localStorage.getItem("accessToken");
    if (!token) {
      console.error("توکن یافت نشد");
      return;
    }

    const config = useRuntimeConfig();
    const apiBase = config.public.apiBase;

    const passwordData = {
      current_password: passwordForm.value.currentPassword,
      new_password: passwordForm.value.newPassword,
    };

    const { data, error } = await useFetch(`${apiBase}me/change-password/`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify(passwordData),
    });

    if (error.value) {
      ElMessage.error("خطا در تغییر رمز عبور: " + (error.value.message || ""));
    } else {
      ElMessage.success("رمز عبور با موفقیت تغییر یافت");
      passwordModalVisible.value = false;
    }
  } catch (err) {
    console.error("خطای ناگهانی:", err);
    ElMessage.error("خطای ناگهانی در تغییر رمز عبور");
  }
};

// Fill form with user data
watchEffect(() => {
  if (user.value) {
    form.value.name = user.value.first_name || "";
    form.value.lastName = user.value.last_name || "";
    form.value.username = user.value.username || "";
    form.value.email = user.value.email || "";
    form.value.password = ""; // Password is not pre-filled
  }
});

// Save form data
const save = async () => {
  try {
    const token = localStorage.getItem("accessToken");
    if (!token) {
      console.error("توکن یافت نشد");
      return;
    }

    const config = useRuntimeConfig();
    const apiBase = config.public.apiBase;

    const userData = {
      first_name: form.value.name,
      last_name: form.value.lastName,
      username: form.value.username,
      email: form.value.email,
    };

    const { data, error } = await useFetch(`${apiBase}me/`, {
      method: "PUT",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify(userData),
    });

    if (error.value) {
      ElMessage.error("خطا در بروزرسانی اطلاعات: " + (error.value.message || ""));
    } else {
      ElMessage.success("اطلاعات با موفقیت بروزرسانی شد");

      // Update local user state with the new data
      if (data.value) {
        // Update the user in the auth store
        user.value = {
          ...user.value,
          first_name: userData.first_name,
          last_name: userData.last_name,
          username: userData.username,
          email: userData.email,
        };

        // Also update in localStorage to persist changes
        if (localStorage.getItem("user")) {
          const storedUser = JSON.parse(localStorage.getItem("user"));
          localStorage.setItem(
            "user",
            JSON.stringify({
              ...storedUser,
              first_name: userData.first_name,
              last_name: userData.last_name,
              username: userData.username,
              email: userData.email,
            })
          );
        }
      }

      // Reset editing state
      Object.keys(isEditing.value).forEach((key) => {
        isEditing.value[key] = false;
      });
    }
  } catch (err) {
    console.error("خطای ناگهانی:", err);
    ElMessage.error("خطای ناگهانی در بروزرسانی اطلاعات");
  }
};

// Logout and redirect to login page
const logout = async () => {
  await authLogout();
  router.push("/login");
};
</script>

<style scoped>
.form-container {
  @apply space-y-4;
}

.el-form-item__label {
  @apply text-right !important;
}

.rtl {
  direction: rtl;
}

/* استایل‌های سفارشی برای مودال */
:deep(.el-dialog) {
  /* وسط‌چین کردن مودال */
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  margin: 0 auto !important;
  top: 50%;
  transform: translateY(-50%);
  max-height: 90vh; /* محدود کردن ارتفاع مودال */
}

/* تیره‌تر کردن پس‌زمینه مودال */
:deep(.el-overlay) {
  background-color: rgba(0, 0, 0, 0.8) !important; /* پس‌زمینه تیره‌تر */
}

/* اطمینان از اینکه محتوای مودال اسکرول‌پذیر است */
:deep(.el-dialog__body) {
  overflow-y: auto;
  max-height: 70vh; /* محدود کردن ارتفاع محتوای مودال */
}

/* استایل‌های اضافی برای بهبود ظاهر */
:deep(.el-dialog__header) {
  text-align: right;
  padding-bottom: 10px;
}

:deep(.el-dialog__footer) {
  padding-top: 10px;
}
</style>