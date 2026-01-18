<template>
 <div>
    <button @click="selectFile">上传用户信息</button>
    <input type="file" ref="fileInput" style="display: none" @change="handleFileChange" />
  </div>

  <HelloWorld/>
</template>

<script>
import * as XLSX from 'xlsx';
import axios from 'axios';
import HelloWorld from './components/HelloWorld.vue'

export default {
  name: 'App',
  components: {
    HelloWorld
  },
  methods: {
    selectFile() {
      this.$refs.fileInput.click();
    },
    handleFileChange(e) {
      const files = e.target.files;
      console.log("点击了上传");
      if (files && files[0]) {
        this.parseExcel(files[0]);
      }
    },
    parseExcel(file) {
      const reader = new FileReader();
      reader.onload = (e) => {
        const data = e.target.result;
        const workbook = XLSX.read(data, { type: 'binary' });
        const sheetName = workbook.SheetNames[0];
        const worksheet = workbook.Sheets[sheetName];
        const jsonData = XLSX.utils.sheet_to_json(worksheet, { header: 1 });
        // 假设前三列是我们需要的数据
        const accounts = jsonData.map((row) => {
          return { momo: row[0], token: row[1].trim().replace(/'/g, '"'), proxy: row[2] ? row[2] : null };
        }).slice(1); // 假设第一行是标题行，从第二行开始是数据
        this.postAccounts(accounts);
      };
      reader.onerror = (error) => {
        console.error('Error reading file:', error);
      };
      reader.readAsBinaryString(file);
    },
    postAccounts(accounts) {
      axios.post('/addAccounts', accounts)
        .then((response) => {
          console.log('Data posted successfully', response);
          alert("上传成功！");
        })
        .catch((error) => {
          alert("上传失败！");
          console.error('Error posting data', error);
        });
    }
  }
}
</script>

<style>
#app {
  font-family: Avenir, Helvetica, Arial, sans-serif;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
  text-align: center;
  color: #2c3e50;
  margin-top: 60px;
}
</style>
