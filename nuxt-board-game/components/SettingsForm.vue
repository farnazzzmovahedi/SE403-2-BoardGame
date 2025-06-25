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
          placeholder="Your name"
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
          placeholder="Your last name"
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
          placeholder="Your username"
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
          placeholder="Your email"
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
          placeholder="Password"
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
          خروج از حساب کاربری
        </el-button>
      </el-form-item>
    </el-form>
  </div>
</template>

<script setup>
import { ref, watchEffect } from 'vue';
import { useAuth } from '~/composables/useAuth';
import { useRouter } from 'vue-router';
import { ElMessage } from 'element-plus';
import { useRuntimeConfig } from '#imports';

// State and composables
const { user, logout: authLogout } = useAuth();
const router = useRouter();

const form = ref({
  name: '',
  lastName: '',
  username: '',
  email: '',
  password: '',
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

const emit = defineEmits(['openPasswordModal']);

// Open password change modal
const openPasswordModal = () => {
  emit('openPasswordModal');
};

// Fill form with user data
watchEffect(() => {
  if (user.value) {
    form.value.name = user.value.first_name || '';
    form.value.lastName = user.value.last_name || '';
    form.value.username = user.value.username || '';
    form.value.email = user.value.email || '';
    form.value.password = ''; // Password is not pre-filled
  }
});

// Save form data
const save = async () => {
  try {
    const token = localStorage.getItem('accessToken');
    if (!token) {
      ElMessage.error('Token not found');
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
      method: 'PUT',
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify(userData),
    });

    if (error.value) {
      // Extract error message from backend response
      let errorMessage = 'Error updating information';
      if (error.value.data) {
        if (typeof error.value.data === 'string') {
          errorMessage = error.value.data;
        } else if (error.value.data.detail) {
          errorMessage = error.value.data.detail;
        } else if (error.value.data.non_field_errors) {
          errorMessage = error.value.data.non_field_errors.join(', ');
        } else if (typeof error.value.data === 'object') {
          errorMessage = Object.entries(error.value.data)
            .map(([key, value]) => `${key}: ${Array.isArray(value) ? value.join(', ') : value}`)
            .join('; ');
        }
      }
      console.error('Server error response:', error.value.data);
      ElMessage.error(errorMessage);
    } else {
      ElMessage.success('Information updated successfully');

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
        if (localStorage.getItem('user')) {
          const storedUser = JSON.parse(localStorage.getItem('user'));
          localStorage.setItem(
            'user',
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
    console.error('Unexpected error:', err);
    ElMessage.error('Unexpected error in updating information');
  }
};

// Logout and redirect to login page
const logout = async () => {
  await authLogout();
  router.push('/login');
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

/* Custom styles for modal */
:deep(.el-dialog) {
  /* Center the modal */
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  margin: 0 auto !important;
  top: 50%;
  transform: translateY(-50%);
  max-height: 90vh; /* Limit modal height */
}

/* Darker modal background */
:deep(.el-overlay) {
  background-color: rgba(0, 0, 0, 0.8) !important; /* Darker background */
}

/* Ensure modal content is scrollable */
:deep(.el-dialog__body) {
  overflow-y: auto;
  max-height: 70vh; /* Limit modal content height */
}

/* Additional styles for better appearance */
:deep(.el-dialog__header) {
  text-align: right;
  padding-bottom: 10px;
}

:deep(.el-dialog__footer) {
  padding-top: 10px;
}
</style>
